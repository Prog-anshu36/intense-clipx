import { useRef, useState } from "react";
import { FileVideo2, UploadCloud } from "lucide-react";

const ACCEPTED_TYPES = ["video/mp4", "video/quicktime", "video/x-matroska", "video/webm"];

export default function VideoUploader({ onSelected, selected }) {
  const input = useRef(null);
  const [error, setError] = useState("");

  function select(file) {
    if (!file) return;
    if (!ACCEPTED_TYPES.includes(file.type)) {
      setError("Choose an MP4, MOV, MKV, or WEBM video.");
      return;
    }
    setError("");
    onSelected(file);
  }

  return <section className={`uploader ${selected ? "has-file" : ""}`} onDragOver={(event) => event.preventDefault()} onDrop={(event) => { event.preventDefault(); select(event.dataTransfer.files[0]); }}>
    <input ref={input} type="file" accept=".mp4,.mov,.mkv,.webm" hidden onChange={(event) => select(event.target.files[0])} />
    <span className="upload-icon">{selected ? <FileVideo2 size={28} /> : <UploadCloud size={28} />}</span>
    <div className="upload-copy"><strong>{selected ? selected.name : "Drop your long-form video here"}</strong><span>{selected ? `${(selected.size / 1024 / 1024).toFixed(1)} MB · Ready to upload` : "MP4, MOV, MKV or WEBM · up to 2 GB"}</span></div>
    <button className="secondary-button" type="button" onClick={() => input.current?.click()}>{selected ? "Change file" : "Choose local file"}</button>
    {error && <p className="error">{error}</p>}
  </section>;
}
