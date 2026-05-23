from datetime import datetime
from io import BytesIO
from typing import Dict

import cv2
import numpy as np
import streamlit as st
from PIL import Image

from utils.emotion_detection import analyze_emotion
from utils.eye_contact import analyze_eye_contact
from utils.feedback_generator import generate_feedback
from utils.posture_analysis import analyze_posture
from utils.scoring import compute_scores
from utils.speech_analysis import analyze_speech, transcribe_audio
from utils.database import save_session


def _image_to_frame(uploaded_image) -> np.ndarray:
    image = Image.open(BytesIO(uploaded_image.getvalue())).convert("RGB")
    return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)


def _aggregate_behavior(samples) -> Dict[str, float]:
    if not samples:
        return {"eye_contact": 50, "head_centering": 50, "posture": 50, "emotion_confidence": 55}
    keys = ["eye_contact", "head_centering", "posture", "emotion_confidence"]
    return {key: round(sum(float(sample.get(key, 0)) for sample in samples) / len(samples), 1) for key in keys}


def render() -> None:
    st.markdown(
        """
        <div class="iq-page-head">
          <div>
            <div class="iq-kicker">Practice room</div>
            <h1>Live Interview</h1>
          </div>
          <span class="iq-muted">Answer, capture behavior signals, and finish with AI coaching.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    questions = st.session_state.get("questions", [])
    if not questions:
        st.markdown(
            """
            <div class="iq-alert">
              Generate an interview from <strong>Interview Selection</strong> first.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        f"""
        <div class="iq-stat-grid">
          <div class="iq-stat"><strong>{st.session_state.selected_company}</strong><span>Company</span></div>
          <div class="iq-stat"><strong>{st.session_state.selected_role}</strong><span>Role</span></div>
          <div class="iq-stat"><strong>{len(questions)}</strong><span>Questions</span></div>
          <div class="iq-stat"><strong>{len(st.session_state.behavior_samples)}</strong><span>Webcam samples</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    duration = st.slider("Interview duration estimate per answer (seconds)", 30, 240, 120, step=15)
    tab_answer, tab_capture, tab_submit = st.tabs(["Questions", "Webcam", "Finish"])

    with tab_answer:
        st.progress(min(1.0, len([a for a in st.session_state.answers if a.strip()]) / len(questions)))
        for index, item in enumerate(questions):
            with st.expander(f"Q{index + 1}: {item['type']} · {item['competency']}", expanded=index == 0):
                st.markdown(
                    f"""
                    <div class="iq-question">
                      <span class="iq-chip iq-chip-warm">{item['type']}</span>
                      <p><strong>{item['question']}</strong></p>
                      <span class="iq-muted">{item['competency']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.session_state.answers[index] = st.text_area(
                    "Answer transcript or notes",
                    value=st.session_state.answers[index],
                    height=120,
                    key=f"answer-{index}",
                )

    with tab_capture:
        st.markdown(
            """
            <div class="iq-alert">
              Capture at least one clear face and upper-body frame for eye contact, posture,
              emotion, head centering, and confidence signals.
            </div>
            """,
            unsafe_allow_html=True,
        )
        camera = st.camera_input("Webcam frame")
        if camera and st.button("Analyze Captured Frame"):
            frame = _image_to_frame(camera)
            emotion = analyze_emotion(frame)
            eye = analyze_eye_contact(frame)
            posture = analyze_posture(frame)
            sample = {
                "time": datetime.utcnow().isoformat(),
                "emotion": emotion["emotion"],
                "emotion_confidence": emotion["confidence"],
                **eye,
                **posture,
            }
            st.session_state.behavior_samples.append(sample)
            cols = st.columns(4)
            cols[0].metric("Eye contact", f"{sample['eye_contact']}%")
            cols[1].metric("Posture", f"{sample['posture']}%")
            cols[2].metric("Emotion", str(sample["emotion"]).title())
            cols[3].metric("Confidence signal", f"{sample['emotion_confidence']}%")

    with tab_submit:
        st.markdown(
            """
            <div class="iq-card">
              <h3>Finish and score</h3>
              <p class="iq-muted">Upload audio for Whisper transcription, or use the typed answers as your transcript.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        audio = st.file_uploader("Upload recorded answer audio for Whisper transcription", type=["wav", "mp3", "m4a", "webm"])
        manual_transcript = "\n\n".join(st.session_state.answers).strip()
        if st.button("Finish Interview And Generate Feedback", type="primary"):
            with st.spinner("Analyzing speech, behavior, scores, and coaching feedback..."):
                whisper_text = transcribe_audio(audio) if audio else ""
                transcript = whisper_text or manual_transcript or "No spoken answer transcript was provided."
                speech = analyze_speech(transcript, duration_seconds=max(duration, 30) * len(questions))
                behavior = _aggregate_behavior(st.session_state.behavior_samples)
                scores = compute_scores(behavior, speech)
                feedback = generate_feedback(
                    st.session_state.selected_company,
                    st.session_state.selected_role,
                    transcript,
                    scores,
                    speech,
                )
                session = {
                    "candidate": st.session_state.candidate,
                    "company": st.session_state.selected_company,
                    "role": st.session_state.selected_role,
                    "questions": questions,
                    "answers": st.session_state.answers,
                    "transcript": transcript,
                    "speech": speech,
                    "behavior_samples": st.session_state.behavior_samples,
                    "behavior_summary": behavior,
                    "scores": scores,
                    "feedback": feedback,
                }
                session["id"] = save_session(session)
                st.session_state.latest_session = session
            st.success("Interview complete. Open Analytics or Final Report.")
