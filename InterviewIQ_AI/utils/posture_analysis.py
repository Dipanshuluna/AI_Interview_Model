from typing import Dict

import cv2
import numpy as np


def _pose_module():
    try:
        import mediapipe as mp

        return mp.solutions.pose
    except Exception:
        try:
            import mediapipe.python.solutions.pose as pose

            return pose
        except Exception:
            return None


def _opencv_posture_fallback(frame: np.ndarray) -> Dict[str, float]:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, 1.1, 5)
    if len(faces) == 0:
        return {"posture": 45.0, "shoulder_balance": 45.0, "visibility": 35.0}

    x, y, w, h = max(faces, key=lambda item: item[2] * item[3])
    center_x = x + w / 2
    frame_center = frame.shape[1] / 2
    centering = max(0.0, min(100.0, 100 - abs(center_x - frame_center) / max(frame_center, 1) * 100))
    upper_body_visibility = max(35.0, min(100.0, 100 - (y / max(frame.shape[0], 1)) * 120 + min(h / max(frame.shape[0], 1), 0.35) * 80))
    posture = 0.62 * centering + 0.38 * upper_body_visibility
    return {
        "posture": round(posture, 1),
        "shoulder_balance": round(centering, 1),
        "visibility": round(upper_body_visibility, 1),
    }


def analyze_posture(frame: np.ndarray) -> Dict[str, float]:
    """Score upright posture from shoulder level, center alignment, and visibility."""
    if frame is None:
        return {"posture": 0.0, "shoulder_balance": 0.0, "visibility": 0.0}

    pose_module = _pose_module()
    if pose_module is None:
        return _opencv_posture_fallback(frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    try:
        with pose_module.Pose(static_image_mode=True, model_complexity=1) as pose:
            result = pose.process(rgb)
            if not result.pose_landmarks:
                return _opencv_posture_fallback(frame)

            lm = result.pose_landmarks.landmark
            left = lm[pose_module.PoseLandmark.LEFT_SHOULDER]
            right = lm[pose_module.PoseLandmark.RIGHT_SHOULDER]
            nose = lm[pose_module.PoseLandmark.NOSE]
            visibility = ((left.visibility + right.visibility + nose.visibility) / 3) * 100
            shoulder_balance = max(0.0, 100 - abs(left.y - right.y) * 900)
            center = (left.x + right.x) / 2
            centering = max(0.0, 100 - abs(nose.x - center) * 250)
            posture = 0.48 * shoulder_balance + 0.32 * centering + 0.2 * visibility
            return {
                "posture": round(min(100.0, posture), 1),
                "shoulder_balance": round(shoulder_balance, 1),
                "visibility": round(visibility, 1),
            }
    except Exception:
        return _opencv_posture_fallback(frame)
