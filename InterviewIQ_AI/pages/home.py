import json
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parents[1]


def _companies():
    return json.loads((ROOT / "data" / "companies.json").read_text(encoding="utf-8"))


def render() -> None:
    st.markdown(
        """
        <div class="iq-hero">
          <div class="iq-hero-grid">
            <div>
              <span class="iq-chip iq-chip-warm">Company-specific AI mock interviews</span>
              <h1 class="iq-title">InterviewIQ AI</h1>
              <p class="iq-subtitle">
                Practice realistic interviews for top companies, get AI-generated questions, analyze
                webcam behavior and speech, then leave with a polished performance report.
              </p>
            </div>
            <div class="iq-hero-panel">
              <div class="iq-step">
                <span class="iq-step-num">1</span>
                <div><strong>Select a track</strong><br><span class="iq-muted">Company, role, and question count.</span></div>
              </div>
              <div class="iq-step">
                <span class="iq-step-num">2</span>
                <div><strong>Practice live</strong><br><span class="iq-muted">Answer questions with camera and audio signals.</span></div>
              </div>
              <div class="iq-step">
                <span class="iq-step-num">3</span>
                <div><strong>Improve fast</strong><br><span class="iq-muted">Scores, coaching feedback, and PDF report.</span></div>
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="iq-stat-grid">
          <div class="iq-stat"><strong>6</strong><span>Company tracks</span></div>
          <div class="iq-stat"><strong>5</strong><span>Career roles</span></div>
          <div class="iq-stat"><strong>12+</strong><span>AI behavior signals</span></div>
          <div class="iq-stat"><strong>PDF</strong><span>Downloadable report</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="iq-page-head">
          <div>
            <div class="iq-kicker">Explore</div>
            <h1>Popular Company Tracks</h1>
          </div>
          <span class="iq-muted">Built for fast hackathon demos and real practice sessions.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(3)
    for index, company in enumerate(_companies()):
        with cols[index % 3]:
            chips = "".join(f"<span class='iq-chip'>{role}</span>" for role in company["roles"][:3])
            initials = "".join(part[0] for part in company["name"].split()[:2]).upper()
            st.markdown(
                f"""
                <div class="iq-card">
                  <div class="iq-company-logo">{initials}</div>
                  <h3>{company['name']}</h3>
                  <p class="iq-muted">{company['domain']} · {company['difficulty']}</p>
                  <p>{company['accent']}</p>
                  <div>{chips}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="iq-alert">
          Start from <strong>Interview Selection</strong>, then move to <strong>Live Interview</strong>
          for webcam, speech, scoring, analytics, and final report generation.
        </div>
        """,
        unsafe_allow_html=True,
    )
