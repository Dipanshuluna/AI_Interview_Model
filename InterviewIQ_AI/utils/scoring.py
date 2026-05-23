from typing import Dict


def clamp(value: float) -> float:
    return round(max(0.0, min(100.0, value)), 1)


def compute_scores(behavior: Dict[str, float], speech: Dict[str, object], answer_quality: float = 72) -> Dict[str, float]:
    confidence = clamp(
        0.35 * float(behavior.get("eye_contact", 0))
        + 0.25 * float(behavior.get("emotion_confidence", 0))
        + 0.2 * float(behavior.get("head_centering", 0))
        + 0.2 * float(answer_quality)
    )
    communication = clamp(float(speech.get("communication", 55)))
    posture = clamp(float(behavior.get("posture", 45)))
    professionalism = clamp(0.42 * posture + 0.34 * communication + 0.24 * confidence)
    overall = clamp(0.3 * confidence + 0.28 * communication + 0.22 * professionalism + 0.2 * posture)
    return {
        "Confidence": confidence,
        "Communication": communication,
        "Professionalism": professionalism,
        "Posture": posture,
        "Overall": overall,
    }


def grade(score: float) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 72:
        return "Strong"
    if score >= 58:
        return "Developing"
    return "Needs Practice"
