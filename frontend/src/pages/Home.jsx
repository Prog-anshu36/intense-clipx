import { useEffect, useRef, useState } from "react";
import { Bell, Search, Sparkles, WandSparkles } from "lucide-react";
import ClipCard from "../components/ClipCard";
import Navbar from "../components/Navbar";
import ProcessingStatus from "../components/ProcessingStatus";
import VideoUploader from "../components/VideoUploader";
import { getClips, getDownloadAllUrl } from "../services/clipService";
import { uploadVideo } from "../services/uploadService";
import { getProcessingStatus, getRecentProcessing, startProcessing } from "../services/processingService";

export default function Home() {
  const [video, setVideo] = useState(null);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [processing, setProcessing] = useState(null);
  const [recentJobs, setRecentJobs] = useState([]);
  const [clips, setClips] = useState([]);
  const timer = useRef(null);

  useEffect(() => {
    getRecentProcessing().then((jobs) => {
      setRecentJobs(jobs);
      const active = jobs.find((job) => ["queued", "processing"].includes(job.status));
      if (active) poll(active.job_id);
    }).catch(() => {});
    return () => clearTimeout(timer.current);
  }, []);

  async function poll(jobId) {
    try {
      const current = await getProcessingStatus(jobId);
      setProcessing(current);
      setRecentJobs((jobs) => [current, ...jobs.filter((job) => job.job_id !== current.job_id)].slice(0, 8));
      if (current.status === "completed") setClips(await getClips(jobId));
      else if (current.status !== "failed") timer.current = setTimeout(() => poll(jobId), 2500);
    } catch (reason) {
      setError(reason.message);
    }
  }

  async function generateClips() {
    if (!video) return;
    setError(""); setClips([]); setProgress(0);
    try {
      const uploaded = await uploadVideo(video, setProgress);
      setResult(uploaded);
      setProcessing(await startProcessing(uploaded.job_id));
      timer.current = setTimeout(() => poll(uploaded.job_id), 1500);
    } catch (reason) { setError(reason.message); }
  }

  return <div className="app-shell"><Navbar /><div className="workspace">
    <header className="topbar"><label className="search-box"><Search size={17} /><input aria-label="Search projects" placeholder="Search projects" /><kbd>Ctrl K</kbd></label><div className="top-actions"><span className="privacy-chip"><Sparkles size={15} /> AI runs locally</span><button className="icon-button" aria-label="Notifications"><Bell size={18} /></button><span className="user-avatar">A</span></div></header>
    <main className="dashboard">
      <section className="hero-card"><span className="hero-kicker"><WandSparkles size={15} /> AI-powered clipping studio</span><h1>Turn long videos into <span>standout clips</span></h1><p>Upload once. INTENSITY finds the strongest moments, creates 50-second vertical edits, adds animated captions, and checks quality.</p><VideoUploader onSelected={setVideo} selected={video} /><div className="hero-actions"><button className="primary-button" type="button" disabled={!video || processing?.status === "processing"} onClick={generateClips}><Sparkles size={17} /> Generate clips</button><span>Private · Local-first · No publishing</span></div>{progress > 0 && progress < 100 && <div className="upload-progress"><span style={{ width: `${progress}%` }} /></div>}</section>
      {error && <div className="alert error">{error}</div>}
      {result && <div className="media-meta"><span>Upload verified</span><strong>{result.metadata.width}×{result.metadata.height}</strong><strong>{Math.round(result.metadata.duration_seconds / 60)} min</strong><strong>{result.metadata.video_codec.toUpperCase()}</strong></div>}
      <ProcessingStatus processing={processing} />
      {recentJobs.length > 0 && <section className="job-history"><div className="section-heading"><div><span className="section-kicker">RECENT VIDEOS</span><h2>Generation history</h2></div></div><div className="job-list">{recentJobs.map((job) => <button className="job-row" type="button" key={job.job_id} onClick={() => poll(job.job_id)}><span className="job-indicator"><i className={job.status} />{job.status}</span><strong>{job.stage.replaceAll("_", " ")}</strong><span>{job.progress}%</span><span>{job.estimated_remaining_seconds == null ? "—" : `~${Math.ceil(job.estimated_remaining_seconds / 60)} min left`}</span></button>)}</div></section>}
      <section className="results-section"><div className="section-heading"><div><span className="section-kicker">OUTPUT LIBRARY</span><h2>Your approved clips</h2></div>{clips.length > 1 && <a className="download-button" href={getDownloadAllUrl(result.job_id)} download>Download all</a>}</div>
        {processing?.status === "completed" && clips.length === 0 && <div className="empty-state">No clips passed every quality check. Review the source or run it again.</div>}
        {!processing && clips.length === 0 && <div className="empty-state"><span className="empty-icon"><Sparkles size={26} /></span><strong>Your clips will appear here</strong><span>Each result includes its source timestamp, potential score, quality score, preview, and download.</span></div>}
        <div className="clips">{clips.map((clip) => <ClipCard key={clip.clip_id} clip={clip} />)}</div>
      </section>
    </main>
  </div></div>;
}
