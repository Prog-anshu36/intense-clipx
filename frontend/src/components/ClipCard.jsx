import DownloadButton from "./DownloadButton";
import QualityBadge from "./QualityBadge";
import ViralScore from "./ViralScore";

export default function ClipCard({ clip }) {
  return <article className="clip-card">
    <div className="clip-preview"><video controls preload="metadata" src={clip.download_url} /></div>
    <div className="clip-details"><span className="clip-time">Source {clip.start_seconds.toFixed(1)}s–{clip.end_seconds.toFixed(1)}s</span><div><ViralScore score={clip.viral_score} /> <QualityBadge score={clip.quality_score} /></div><DownloadButton href={clip.download_url} /></div>
  </article>;
}
