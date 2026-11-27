const API_ROOT = import.meta.env.VITE_API_ROOT ?? (import.meta.env.DEV ? "http://127.0.0.1:8000" : "");
const API_BASE_URL = API_ROOT + "/api/v1";

export async function getClips(jobId) {
  const response = await fetch(API_BASE_URL + "/clips/jobs/" + jobId);
  const body = await response.json();
  if (!response.ok) throw new Error(body.detail ?? "Could not retrieve clips.");
  return body.map((clip) => ({ ...clip, download_url: API_ROOT + clip.download_url }));
}

export function getDownloadAllUrl(jobId) {
  return API_BASE_URL + "/clips/jobs/" + jobId + "/download";
}
