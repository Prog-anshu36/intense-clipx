export default function DownloadButton({ href, children = "Download clip" }) {
  return <a className="download-button" href={href} download>{children}</a>;
}
