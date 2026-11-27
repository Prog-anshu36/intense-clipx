"""Concrete local V1 pipeline connecting implemented processing modules."""

import json
import shutil
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

from backend.captions.caption_generator import CaptionGenerator
from backend.clip_selection.selection_service import SelectionService
from backend.config import Settings
from backend.database.models import ClipRecord
from backend.database.repositories import Repository
from backend.editing.video_renderer import VideoRenderer
from backend.ingestion.video_probe import VideoProbe
from backend.intelligence.chunk_intelligence import ChunkIntelligenceService
from backend.intelligence.context_manager import ContextManager
from backend.intelligence.llm_router import LLMRouter
from backend.intelligence.transcript_chunker import TranscriptChunker
from backend.intelligence.video_summarizer import VideoSummarizer
from backend.media.audio.audio_extractor import AudioExtractor
from backend.media.audio.silence_detector import SilenceDetector
from backend.media.ffmpeg.ffmpeg_runner import FFmpegRunner
from backend.media.video.frame_extractor import FrameExtractor
from backend.media.video.scene_detector import SceneDetector
from backend.media.video.video_analyzer import VideoAnalyzer
from backend.orchestration.progress_tracker import ProgressTracker
from backend.quality_control.content_reviewer import ContentReviewer
from backend.quality_control.qc_service import QCService
from backend.quality_control.technical_validator import TechnicalValidator
from backend.storage.path_manager import PathManager
from backend.transcription.timestamp_processor import TimestampProcessor
from backend.transcription.transcription_service import TranscriptionService
from backend.transcription.whisper_engine import WhisperEngine
from backend.viral_detection.candidate_generator import CandidateMoment


class Pipeline:
    def __init__(self, settings: Settings, repository: Repository) -> None:
        self.settings = settings
        self.repository = repository
        self.paths = PathManager(settings.storage_root)

    def run(self, job_id: str) -> None:
        job = self.repository.get_job(job_id)
        if job is None:
            raise ValueError(f"Unknown job: {job_id}.")
        source = Path(job.source_path)
        tracker = ProgressTracker(self.repository, job_id)
        stage = "initialization"
        try:
            ffmpeg = FFmpegRunner(self.settings.ffmpeg_path)
            probe = VideoProbe(self.settings.ffprobe_path)
            transcription = TranscriptionService(
                WhisperEngine(self.settings.whisper_model, self.settings.whisper_compute_type),
                self.settings.storage_root,
            )
            saved_transcript = transcription.load(job_id)
            stage = "media_processing"
            tracker.stage(stage, 10)
            video = VideoAnalyzer().analyze(source)
            if saved_transcript is None:
                audio_path = AudioExtractor(ffmpeg).extract_for_transcription(
                    source, self.paths.audio_path(job_id)
                )
                SilenceDetector(ffmpeg).detect(audio_path)
                FrameExtractor().extract(source, self.paths.frames_path(job_id))
                SceneDetector().detect(source)

            stage = "transcription"
            tracker.stage(stage, 30)
            transcript = saved_transcript or transcription.transcribe(
                job_id, self.paths.audio_path(job_id)
            )

            stage = "content_intelligence"
            tracker.stage(stage, 48)
            client = LLMRouter(self.settings).client()
            chunks = TranscriptChunker(
                self.settings.transcript_chunk_max_characters,
                self.settings.transcript_chunk_overlap_segments,
            ).chunk(transcript)
            context = ContextManager()
            analyses, candidates, summary = self._load_intelligence_checkpoint(job_id, len(chunks))
            for analysis in analyses:
                context.update({"summary": analysis["summary"]})
            intelligence = ChunkIntelligenceService(client)
            for chunk in chunks[len(analyses) :]:
                result = intelligence.analyze(chunk, context.context())
                analyses.append(result.analysis)
                candidates.extend(result.candidates)
                context.update({"summary": result.analysis["summary"]})
                self._save_intelligence_checkpoint(job_id, analyses, candidates)
                tracker.stage("content_intelligence", 48 + round(15 * len(analyses) / max(len(chunks), 1)))
            summary = summary or VideoSummarizer(client).summarize(analyses)
            self._save_intelligence_checkpoint(job_id, analyses, candidates, summary)

            stage = "clip_selection"
            tracker.stage(stage, 65)
            selections = SelectionService().select(candidates, transcript, video.duration_seconds)[
                : self.settings.max_output_clips
            ]

            stage = "rendering"
            tracker.stage(stage, 75)
            timestamp_processor = TimestampProcessor()
            renderer = VideoRenderer(ffmpeg, self.settings.render_preset, self.settings.render_crf)
            caption_generator = CaptionGenerator()
            qc = QCService(TechnicalValidator(probe), ContentReviewer(client, self.settings.llm_quality_review))
            for selection in selections:
                clip_id = str(uuid4())
                work_directory = self.paths.rendered_directory(job_id)
                caption_path = work_directory / f"{clip_id}.ass"
                final_path = work_directory / f"{clip_id}.mp4"
                clip_transcript = timestamp_processor.slice_and_offset(
                    transcript, selection.start_seconds, selection.end_seconds
                )
                caption_generator.generate(clip_transcript, caption_path)
                renderer.render(source, final_path, selection.start_seconds, caption_path=caption_path)

                stage = "quality_control"
                tracker.stage(stage, 90)
                excerpt = " ".join(segment.text for segment in clip_transcript.segments)
                report = qc.evaluate(final_path, caption_path, excerpt)
                if report.status == "approved":
                    approved_path = self.paths.approved_directory(job_id) / final_path.name
                    shutil.copy2(final_path, approved_path)
                    self.repository.add_clip(
                        ClipRecord(
                            clip_id,
                            job_id,
                            str(approved_path),
                            selection.start_seconds,
                            selection.end_seconds,
                            selection.viral_score,
                            report.overall_score,
                            "approved",
                        )
                    )
                else:
                    failed_path = self.paths.failed_directory(job_id) / final_path.name
                    shutil.copy2(final_path, failed_path)
            tracker.complete()
        except Exception as error:
            tracker.fail(stage, error)
            raise

    def _load_intelligence_checkpoint(
        self, job_id: str, chunk_count: int
    ) -> tuple[list[dict], list[CandidateMoment], dict | None]:
        path = self.paths.candidate_path(job_id)
        if not path.is_file():
            return [], [], None
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            if value.get("version") != 2:
                return [], [], None
            analyses = value["analyses"]
            if not isinstance(analyses, list) or len(analyses) > chunk_count:
                return [], [], None
            candidates = [CandidateMoment(**candidate) for candidate in value["candidates"]]
            summary = value.get("summary")
            if summary is not None and not isinstance(summary, dict):
                summary = None
            return analyses, candidates, summary
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            return [], [], None

    def _save_intelligence_checkpoint(
        self,
        job_id: str,
        analyses: list[dict],
        candidates: list[CandidateMoment],
        summary: dict | None = None,
    ) -> None:
        path = self.paths.candidate_path(job_id)
        temporary = path.with_suffix(".saving")
        temporary.write_text(
            json.dumps(
                {
                    "version": 2,
                    "completed_chunks": len(analyses),
                    "analyses": analyses,
                    "summary": summary,
                    "candidates": [asdict(candidate) for candidate in candidates],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        temporary.replace(path)
