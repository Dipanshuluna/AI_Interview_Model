import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]
LOCAL_DB = ROOT / "data" / "local_sessions.json"


def _firebase_client():
    credentials_path = os.getenv("FIREBASE_CREDENTIALS_PATH", str(ROOT / "firebase" / "serviceAccountKey.json"))
    if not os.path.exists(credentials_path):
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(credentials_path))
        return firestore.client()
    except Exception:
        return None


def save_session(session: Dict[str, object]) -> str:
    session = dict(session)
    session.setdefault("created_at", datetime.utcnow().isoformat())
    session_id = session.get("id") or f"iq-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    session["id"] = session_id

    db = _firebase_client()
    if db:
        db.collection("interview_sessions").document(str(session_id)).set(session)
        return str(session_id)

    LOCAL_DB.parent.mkdir(parents=True, exist_ok=True)
    records = load_sessions()
    existing = [item for item in records if item.get("id") != session_id]
    existing.append(session)
    LOCAL_DB.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    return str(session_id)


def load_sessions() -> List[Dict[str, object]]:
    db = _firebase_client()
    if db:
        try:
            return [doc.to_dict() for doc in db.collection("interview_sessions").stream()]
        except Exception:
            pass
    if not LOCAL_DB.exists():
        return []
    try:
        return json.loads(LOCAL_DB.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
