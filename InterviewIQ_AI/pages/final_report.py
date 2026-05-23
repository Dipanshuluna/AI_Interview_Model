import streamlit as st

from utils.database import load_sessions
from utils.report_generator import build_pdf_report
from utils.scoring import grade


def _current_session():
    if st.session_state.get("latest_session"):
        return st.session_state.latest_session
    sessions = load_sessions()
    return sessions[-1] if sessions else None


def _bullets(items):
    for item in items:
        st.markdown(f"- {item}")


def render() -> None:
    st.markdown(
        """
        <div class="iq-page-head">
          <div>
            <div class="iq-kicker">Interview outcome</div>
            <h1>Final Report</h1>
          </div>
          <span class="iq-muted">Review feedback, question answers, and export the PDF.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    session = _current_session()
    if not session:
        st.markdown(
            """
            <div class="iq-alert">
              Complete an interview to generate the final report.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    scores = session.get("scores", {})
    feedback = session.get("feedback", {})
    overall = float(scores.get("Overall", 0))

    st.markdown(
        f"""
        <div class="iq-hero">
          <div class="iq-hero-grid">
            <div>
              <span class="iq-chip iq-chip-warm">{session.get('company')} · {session.get('role')}</span>
              <h1 class="iq-title">{overall}/100</h1>
              <p class="iq-subtitle">Overall grade: {grade(overall)}. Candidate: {session.get('candidate', 'Candidate')}</p>
            </div>
            <div class="iq-hero-panel">
              <div class="iq-score-large">{grade(overall)}</div>
              <p class="iq-muted">Readiness band based on confidence, communication, posture, and professionalism.</p>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    cols = st.columns(5)
    for index, (key, value) in enumerate(scores.items()):
        cols[index % 5].metric(key, value)

    t1, t2, t3 = st.tabs(["Strengths", "Weaknesses", "Improvement Plan"])
    with t1:
        _bullets(feedback.get("strengths", []))
    with t2:
        _bullets(feedback.get("weaknesses", []))
    with t3:
        _bullets(feedback.get("suggestions", []))

    st.markdown("<div class='iq-kicker'>Question Review</div>", unsafe_allow_html=True)
    for index, question in enumerate(session.get("questions", []), 1):
        answer = ""
        answers = session.get("answers", [])
        if index - 1 < len(answers):
            answer = answers[index - 1]
        with st.expander(f"Q{index}: {question.get('question', '')}"):
            st.markdown(
                f"""
                <div class="iq-question">
                  <span class="iq-chip iq-chip-warm">{question.get('type', 'Question')}</span>
                  <p><strong>{question.get('question', '')}</strong></p>
                  <span class="iq-muted">{question.get('competency', 'Interview competency')}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write(answer or "No typed answer captured.")

    if st.button("Create PDF Report", type="primary"):
        path = build_pdf_report(session)
        st.session_state.report_path = str(path)
        st.success(f"PDF report generated: {path.name}")

    report_path = st.session_state.get("report_path")
    if report_path:
        with open(report_path, "rb") as file:
            st.download_button(
                "Download PDF Report",
                data=file,
                file_name=report_path.split("/")[-1],
                mime="application/pdf",
            )
