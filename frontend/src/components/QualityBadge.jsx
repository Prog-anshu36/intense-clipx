export default function QualityBadge({ score }) {
  const grade = score >= 85 ? "excellent" : score >= 70 ? "good" : "review";
  return <span className={`score-badge ${grade}`}>Quality {score.toFixed(0)}</span>;
}
