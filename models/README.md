# Model storage

Downloaded transcription, vision, and local LLM models are deliberately excluded from Git. Each future model integration must document its source, version, licence, hardware profile, and checksum.

The initial transcription backend is faster-whisper. Set WHISPER_MODEL and WHISPER_COMPUTE_TYPE in .env; run python scripts/download_models.py only when you want to download and verify the configured model.

## Installed local language model

- Source: `Qwen/Qwen2.5-3B-Instruct-GGUF` on Hugging Face (official Qwen repository)
- File: `local_llm/qwen2.5-3b-instruct-q4_k_m.gguf`
- Quantization: Q4_K_M
- Size: 2,104,932,768 bytes
- SHA-256: `626B4A6678B86442240E33DF819E00132D3BA7DDDFE1CDC4FBB18E0A9615C62D`
- Licence: Qwen Research License (see the upstream model repository)
- Runtime profile: CPU-only AVX2 llama.cpp server, 4,096-token runtime context, six CPU threads, one parallel request
- API identity: `local-model` at `http://127.0.0.1:1234/v1`

The GGUF is excluded from Git. Verify the checksum after any replacement or fresh download.
