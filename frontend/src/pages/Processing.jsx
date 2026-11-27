import ProcessingStatus from "../components/ProcessingStatus";

export default function Processing({ processing }) {
  return <main><h1>Processing</h1><ProcessingStatus processing={processing} /></main>;
}
