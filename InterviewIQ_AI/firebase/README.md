# Firebase Setup

InterviewIQ AI works without Firebase by saving sessions to `data/local_sessions.json`.

To enable Firebase:

1. Create a Firebase project.
2. Enable Firestore Database.
3. Generate a service account key from Project Settings > Service accounts.
4. Save it as `firebase/serviceAccountKey.json`.
5. Set `FIREBASE_CREDENTIALS_PATH=firebase/serviceAccountKey.json` in `.env`.

The app automatically falls back to local JSON storage if credentials are missing.
