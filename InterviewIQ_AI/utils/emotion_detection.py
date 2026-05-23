from typing import Dict, Tuple

import cv2
import numpy as np


EMOTION_WEIGHTS = {
    "happy": 88,
    "neutral": 74,
    "surprise": 68,
    "sad": 48,
    "angry": 42,
    "fear": 38,
    "disgust": 34,
}


def analyze_emotion(frame: np.ndarray) -> Dict[str, object]:
    """Analyze facial emotion with DeepFace, falling back to OpenCV face presence."""
    if frame is None:
        return {"emotion": "unknown", "confidence": 0, "face_detected": False}

    try:
        from deepface import DeepFace

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = DeepFace.analyze(rgb, actions=["emotion"], enforce_detection=False, silent=True)
        item = result[0] if isinstance(result, list) else result
        emotion = item.get("dominant_emotion", "neutral")
        confidence = int(EMOTION_WEIGHTS.get(emotion, 60))
        return {"emotion": emotion, "confidence": confidence, "face_detected": True}
    except Exception:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces: Tuple[Tuple[int, int, int, int], ...] = tuple(cascade.detectMultiScale(gray, 1.1, 5))
        return {
            "emotion": "neutral" if faces else "unknown",
            "confidence": 62 if faces else 25,
            "face_detected": bool(faces),
        }
