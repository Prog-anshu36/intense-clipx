const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? (
  import.meta.env.DEV ? "http://127.0.0.1:8000/api/v1" : "/api/v1"
);

async function request(path, options = {}) {
  const response = await fetch(API_BASE_URL + path, options);
  const body = await response.json();
  if (!response.ok) throw new Error(body.detail ?? "Processing request failed.");
  return body;
}

export function startProcessing(jobId) {
  return request("/processing/" + jobId + "/start", { method: "POST" });
}

export function getProcessingStatus(jobId) {
  return request("/processing/" + jobId);
}

export function getRecentProcessing() {
  return request("/processing/recent");
}
