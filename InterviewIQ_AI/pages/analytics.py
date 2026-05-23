import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.database import load_sessions


def _current_session():
    if st.session_state.get("latest_session"):
        return st.session_state.latest_session
    sessions = load_sessions()
    return sessions[-1] if sessions else None


def render() -> None:
    st.markdown(
        """
        <div class="iq-page-head">
          <div>
            <div class="iq-kicker">Performance intelligence</div>
            <h1>Analytics Dashboard</h1>
          </div>
          <span class="iq-muted">Visualize behavioral, speech, and scoring signals.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    session = _current_session()
    if not session:
        st.markdown(
            """
            <div class="iq-alert">
              Complete an interview to view analytics.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    scores = session.get("scores", {})
    speech = session.get("speech", {})
    behavior = session.get("behavior_summary", {})
    samples = session.get("behavior_samples", [])

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Overall", f"{scores.get('Overall', 0)}")
    m2.metric("Eye Contact", f"{behavior.get('eye_contact', 0)}%")
    m3.metric("Speaking Speed", f"{speech.get('wpm', 0)} WPM")
    m4.metric("Fillers", speech.get("filler_count", 0))
    m5.metric("Posture", f"{scores.get('Posture', 0)}")

    left, right = st.columns(2)
    with left:
        score_df = pd.DataFrame({"Metric": list(scores.keys()), "Score": list(scores.values())})
        fig = px.bar(score_df, x="Metric", y="Score", color="Metric", range_y=[0, 100], title="Score Distribution")
        fig.update_layout(
            showlegend=False,
            template="plotly_dark",
            height=360,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f7f9ff",
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        radar = go.Figure()
        radar.add_trace(
            go.Scatterpolar(
                r=list(scores.values()),
                theta=list(scores.keys()),
                fill="toself",
                name="Performance",
            )
        )
        radar.update_layout(
            template="plotly_dark",
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            height=360,
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f7f9ff",
        )
        st.plotly_chart(radar, use_container_width=True)

    if samples:
        df = pd.DataFrame(samples)
        df["sample"] = range(1, len(df) + 1)
        c1, c2 = st.columns(2)
        with c1:
            fig = px.line(df, x="sample", y=["eye_contact", "posture", "head_centering"], markers=True, title="Behavior Timeline")
            fig.update_layout(template="plotly_dark", height=360, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            emotion_counts = df["emotion"].value_counts().reset_index()
            emotion_counts.columns = ["Emotion", "Count"]
            fig = px.pie(emotion_counts, names="Emotion", values="Count", title="Emotion Timeline Summary", hole=0.45)
            fig.update_layout(template="plotly_dark", height=360, paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.markdown(
            """
            <div class="iq-alert">
              No webcam samples were captured. The platform used neutral fallback behavior scores.
            </div>
            """,
            unsafe_allow_html=True,
        )

    filler_words = speech.get("filler_words", [])
    if filler_words:
        filler_df = pd.DataFrame({"Filler": filler_words}).value_counts().reset_index(name="Count")
        fig = px.bar(filler_df, x="Filler", y="Count", title="Filler Word Usage")
        fig.update_layout(template="plotly_dark", height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='iq-kicker'>Transcript</div>", unsafe_allow_html=True)
    st.text_area("Interview transcript", session.get("transcript", ""), height=220, disabled=True)
