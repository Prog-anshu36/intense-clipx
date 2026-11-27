# Quality-control rules

Mandatory technical checks require a 50-second duration within a 50 ms tolerance, 1080×1920 resolution, MP4 container, H.264 video, AAC audio, a non-empty caption artifact, and no sampled unintended black frame. A failed technical check always prevents approval.

Content review is a structured LLM assessment of a natural opening, complete explanation, meaningful ending, and standalone context. If a local LLM is unavailable, no content approval is inferred.

Recoverable technical failures can request at most two retries. Clips that still fail are marked for manual review and are never delivered as approved.
