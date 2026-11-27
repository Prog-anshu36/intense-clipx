import { postVideo } from "./api";

export function uploadVideo(video, onProgress) {
  return postVideo("/uploads", video, onProgress);
}
