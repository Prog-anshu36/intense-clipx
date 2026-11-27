import ClipCard from "../components/ClipCard";

export default function Results({ clips = [] }) {
  return <main><h1>Approved clips</h1><section className="clips">
    {clips.map((clip) => <ClipCard key={clip.clip_id} clip={clip} />)}
  </section></main>;
}
