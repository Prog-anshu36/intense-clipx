const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? (
  import.meta.env.DEV ? "http://127.0.0.1:8000/api/v1" : "/api/v1"
);

export async function postVideo(path, video, onProgress) {
  const request = new XMLHttpRequest();
  const data = new FormData();
  data.append("video", video);

  return new Promise((resolve, reject) => {
    request.open("POST", API_BASE_URL + path);
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress?.(Math.round((event.loaded / event.total) * 100));
    };
    request.onerror = () => reject(new Error("The upload could not reach the API."));
    request.onload = () => {
      const body = request.responseText ? JSON.parse(request.responseText) : null;
      if (request.status >= 200 && request.status < 300) resolve(body);
      else reject(new Error(body?.detail ?? "The upload was rejected."));
    };
    request.send(data);
  });
}
