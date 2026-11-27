"""Versioned prompts that demand bounded, faithful JSON analysis."""

SYSTEM_PROMPT = (
    "You analyze a transcript faithfully. Do not invent facts, speakers, timestamps, or quotes. "
    "Return only a JSON object matching the requested shape."
)


def chunk_prompt(task: str, transcript: str, prior_context: str = "") -> str:
    context = f"Prior context summary:\n{prior_context}\n\n" if prior_context else ""
    return f"{context}Task: {task}\n\nTranscript:\n{transcript}"
