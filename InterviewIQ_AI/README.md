# InterviewIQ AI

InterviewIQ AI is a hackathon-ready AI mock interview platform inspired by Unstop AI Mock Interview. It lets candidates choose company-specific interview tracks, generate AI questions, practice with webcam and speech analysis, view analytics, and download a PDF report.

## Features

- Modern Streamlit dashboard with sidebar navigation, dark mode styling, cards, tabs, metrics, and Plotly charts
- Company-specific interviews for TCS, Deloitte, EY, Infosys, Amazon, and Google
- Role tracks for Software Engineer, Data Analyst, QA Engineer, AI Engineer, and Frontend Developer
- AI question generation through Gemini or OpenAI, with an offline fallback so demos still work
- Webcam behavioral analysis using OpenCV, MediaPipe, and DeepFace
- Eye contact, head centering, posture, emotion, and confidence signals
- Speech transcription through Whisper from uploaded audio
- Speech speed, filler-word, and communication analysis
- AI scoring for confidence, communication, professionalism, posture, and overall performance
- Analytics dashboard with score, radar, emotion, behavior, and filler charts
- Firebase Firestore persistence with local JSON fallback
- PDF report generation with transcript, scores, coaching feedback, and chart-style score bars

## Project Structure

```text
InterviewIQ_AI/
├── app.py
├── requirements.txt
├── README.md
├── assets/
│   └── theme.css
├── reports/
├── data/
│   ├── companies.json
│   └── role_skills.json
├── models/
├── pages/
│   ├── home.py
│   ├── interview_selection.py
│   ├── live_interview.py
│   ├── analytics.py
│   └── final_report.py
├── utils/
│   ├── ai_questions.py
│   ├── emotion_detection.py
│   ├── eye_contact.py
│   ├── posture_analysis.py
│   ├── speech_analysis.py
│   ├── scoring.py
│   ├── feedback_generator.py
│   ├── report_generator.py
│   └── database.py
└── firebase/
    └── README.md
```

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Optional: configure environment variables.

```bash
cp .env.example .env
```

Add one or both AI keys:

```text
OPENAI_API_KEY=your_openai_key
GEMINI_API_KEY=your_gemini_key
```

4. Optional: configure Firebase.

Save your Firebase service account file as `firebase/serviceAccountKey.json` and set:

```text
FIREBASE_CREDENTIALS_PATH=firebase/serviceAccountKey.json
```

Without Firebase, sessions are stored in `data/local_sessions.json`.

5. Run the app.

```bash
streamlit run app.py
```

## Demo Flow

1. Open **Interview Selection**.
2. Pick a company and role.
3. Generate questions.
4. Open **Live Interview**.
5. Type answers, capture webcam frames, and optionally upload answer audio.
6. Finish the interview.
7. Open **Analytics** for charts.
8. Open **Final Report** and generate/download the PDF.

## Notes

- DeepFace and Whisper can download models on first use, so the first run may take longer.
- If Gemini/OpenAI keys are missing, the app uses deterministic interview questions and coaching feedback.
- If webcam samples are not captured, neutral fallback behavior scores are used so scoring and reporting still work for demos.
