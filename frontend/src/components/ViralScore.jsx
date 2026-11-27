export default function ViralScore({ score }) {
  return <span className="score-badge viral">Potential {score.toFixed(0)}</span>;
}
