import os
import re
import tempfile
from typing import Dict, List


FILLERS = ["um", "uh", "like", "actually", "basically", "literally", "you know", "i mean", "sort of", "kind of"]


def transcribe_audio(uploaded_file) -> str:
    """Transcribe uploaded audio with Whisper; return empty text when audio or model is unavailable."""
    if not uploaded_file:
        return ""

    suffix = os.path.splitext(uploaded_file.name)[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        temp_path = tmp.name

    try:
        import whisper

        model = whisper.load_model("base")
        result = model.transcribe(temp_path)
        return str(result.get("text", "")).strip()
    except Exception:
        return ""
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


def analyze_speech(transcript: str, duration_seconds: int = 120) -> Dict[str, object]:
    words = re.findall(r"\b[\w']+\b", transcript.lower())
    word_count = len(words)
    minutes = max(duration_seconds / 60, 0.25)
    wpm = round(word_count / minutes, 1)
    filler_hits: List[str] = []
    padded = f" {transcript.lower()} "
    for filler in FILLERS:
        filler_hits.extend([filler] * len(re.findall(rf"\b{re.escape(filler)}\b", padded)))

    ideal_speed_score = max(0, 100 - abs(wpm - 135) * 1.1)
    filler_penalty = min(35, len(filler_hits) * 4)
    sentence_count = max(1, len(re.findall(r"[.!?]", transcript)) or transcript.count("\n") + 1)
    avg_words = word_count / sentence_count
    concision = max(35, 100 - max(0, avg_words - 24) * 2)
    communication = round(max(0, 0.52 * ideal_speed_score + 0.28 * concision + 20 - filler_penalty), 1)

    return {
        "word_count": word_count,
        "wpm": wpm,
        "filler_words": filler_hits,
        "filler_count": len(filler_hits),
        "communication": communication,
        "pace_label": "Balanced" if 105 <= wpm <= 165 else ("Too fast" if wpm > 165 else "Too slow"),
    }
