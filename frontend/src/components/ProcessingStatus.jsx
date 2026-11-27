import ProcessingSteps from "./ProcessingSteps";

function duration(seconds) {
  if (seconds == null) return "Calculating";
  const safeSeconds = Math.max(0, Math.round(seconds));
  const hours = Math.floor(safeSeconds / 3600);
  const minutes = Math.floor((safeSeconds % 3600) / 60);
  const remainingSeconds = safeSeconds % 60;
  if (hours) return `${hours}h ${minutes}m ${remainingSeconds}s`;
  if (minutes) return `${minutes}m ${remainingSeconds}s`;
  return `${remainingSeconds}s`;
}

export default function ProcessingStatus({ processing }) {
  if (!processing) return null;
  const isActive = ["queued", "processing"].includes(processing.status);
  return <section className="processing-panel" aria-live="polite">
    <div className="processing-heading"><div><span className="section-kicker">LIVE GENERATION STATUS</span><h2>{processing.stage.replaceAll("_", " ")}</h2></div><span className={`job-state ${processing.status}`}>{processing.status}</span></div>
    <div className="processing-summary">
      <strong>{processing.progress}%</strong>
      <span>{isActive ? "Your video is being processed locally" : "Latest processing result"}</span>
    </div>
    <progress max="100" value={processing.progress} />
    <div className="processing-metrics"><div><span>Elapsed time</span><strong>{duration(processing.elapsed_seconds)}</strong></div><div><span>Estimated remaining</span><strong>{isActive ? duration(processing.estimated_remaining_seconds) : "—"}</strong></div><div><span>Approved clips</span><strong>{processing.approved_clip_count ?? 0}</strong></div></div>
    <ProcessingSteps current={processing.stage} />
    {processing.error && <p className="error">{processing.error}</p>}
  </section>;
}
