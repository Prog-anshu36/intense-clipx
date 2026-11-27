const STEPS = ["media_processing", "transcription", "content_intelligence", "clip_selection", "rendering", "quality_control", "complete"];

export default function ProcessingSteps({ current }) {
  const active = Math.max(0, STEPS.indexOf(current));
  return <ol className="processing-steps">
    {STEPS.map((step, index) => <li className={index < active ? "done" : index === active ? "active" : ""} key={step}>
      {step.replaceAll("_", " ")}
    </li>)}
  </ol>;
}
