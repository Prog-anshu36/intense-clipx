import { Clapperboard, FolderKanban, Home, Settings, Sparkles } from "lucide-react";

const items = [[Home, "Home", true], [FolderKanban, "Projects", false], [Clapperboard, "Exports", false]];

export default function Navbar() {
  return <aside className="sidebar">
    <div className="brand"><span className="brand-mark"><Sparkles size={20} /></span><span>intensity</span></div>
    <div className="workspace-card"><span className="workspace-avatar">A</span><div><strong>Anshu's Workspace</strong><small>Local workspace</small></div></div>
    <nav aria-label="Primary navigation">{items.map(([Icon, label, active]) => <button className={`nav-item ${active ? "active" : ""}`} key={label} type="button"><Icon size={18} /><span>{label}</span></button>)}</nav>
    <div className="sidebar-spacer" />
    <button className="nav-item" type="button"><Settings size={18} /><span>Settings</span></button>
    <div className="local-pill"><span className="status-dot" /> Local processing</div>
  </aside>;
}
