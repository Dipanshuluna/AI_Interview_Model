from typing import Dict

import cv2
import numpy as np


def _face_mesh_module():
    try:
        import mediapipe as mp

        return mp.solutions.face_mesh
    except Exception:
        try:
            import mediapipe.python.solutions.face_mesh as face_mesh

            return face_mesh
        except Exception:
            return None


def _opencv_face_fallback(frame: np.ndarray) -> Dict[str, float]:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, 1.1, 5)
    if len(faces) == 0:
        return {"eye_contact": 42.0, "head_centering": 42.0}

    x, _, w, _ = max(faces, key=lambda item: item[2] * item[3])
    frame_center = frame.shape[1] / 2
    face_center = x + w / 2
    centering = max(0.0, min(100.0, 100 - abs(face_center - frame_center) / max(frame_center, 1) * 100))
    return {"eye_contact": round(centering * 0.82, 1), "head_centering": round(centering, 1)}


def analyze_eye_contact(frame: np.ndarray) -> Dict[str, float]:
    """Estimate camera-facing eye contact from face mesh symmetry and nose alignment."""
    if frame is None:
        return {"eye_contact": 0.0, "head_centering": 0.0}

    face_mesh = _face_mesh_module()
    if face_mesh is None:
        return _opencv_face_fallback(frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    try:
        with face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=True, max_num_faces=1) as mesh:
            result = mesh.process(rgb)
            if not result.multi_face_landmarks:
                return _opencv_face_fallback(frame)

            landmarks = result.multi_face_landmarks[0].landmark
            nose = landmarks[1]
            left_eye = landmarks[33]
            right_eye = landmarks[263]
            eye_mid_x = (left_eye.x + right_eye.x) / 2
            horizontal_offset = abs(nose.x - eye_mid_x)
            vertical_balance = abs(nose.y - ((left_eye.y + right_eye.y) / 2))
            eye_contact = max(0.0, min(100.0, 100 - horizontal_offset * 420 - max(0, vertical_balance - 0.12) * 120))
            centering = max(0.0, min(100.0, 100 - abs(nose.x - 0.5) * 220))
            return {"eye_contact": round(eye_contact, 1), "head_centering": round(centering, 1)}
    except Exception:
        return _opencv_face_fallback(frame)
