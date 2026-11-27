# Editing rules

The default is Clean Podcast: a stable centered 9:16 crop, 1080×1920 H.264 video, AAC audio, 30 FPS, loudness normalization, and no decorative transitions.

Dynamic Podcast and Cinematic Podcast can opt into brief, explicitly selected visual effects. The vendored Effects-v1 package is MIT-licensed and preserved in backend/editing/effects_vendor with its font/model notices. Only restrained effects—lean-in, slow-push, spotlight, headline-box, backdrop-word, and timeline—are exposed. Each is limited to four seconds.

Face-safe compositing comes from the effects vendor when used. Reusable base face tracking and active-speaker tracking are not yet implemented, so the default crop remains stable rather than moving unreliably.
