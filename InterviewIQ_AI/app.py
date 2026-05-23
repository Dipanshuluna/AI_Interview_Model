import importlib
from pathlib import Path

import streamlit as st
from streamlit_option_menu import option_menu


ROOT = Path(__file__).resolve().parent
PAGE_MODULES = {
    "Home": "pages.home",
    "Interview Selection": "pages.interview_selection",
    "Live Interview": "pages.live_interview",
    "Analytics": "pages.analytics",
    "Final Report": "pages.final_report",
}


def load_css() -> None:
    css_path = ROOT / "assets" / "theme.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def init_state() -> None:
    defaults = {
        "selected_company": "Amazon",
        "selected_role": "Software Engineer",
        "candidate": "Candidate",
        "questions": [],
        "answers": [],
        "behavior_samples": [],
        "latest_session": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def main() -> None:
    st.set_page_config(page_title="InterviewIQ AI", page_icon="IQ", layout="wide")
    load_css()
    init_state()

    with st.sidebar:
        st.markdown(
            """
            <div class="iq-card">
              <div class="iq-company-logo">IQ</div>
              <h3>InterviewIQ AI</h3>
              <p class="iq-muted">Company-specific AI mock interviews</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected = option_menu(
            None,
            ["Home", "Interview Selection", "Live Interview", "Analytics", "Final Report"],
            icons=["house", "grid", "camera-video", "bar-chart", "file-earmark-text"],
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "transparent"},
                "icon": {"color": "#ff9d42", "font-size": "16px"},
                "nav-link": {"font-size": "15px", "text-align": "left", "margin": "4px 0", "--hover-color": "rgba(255,255,255,.08)"},
                "nav-link-selected": {"background-color": "#ff7a1a", "color": "#111111"},
            },
        )
        st.divider()
        st.text_input("Candidate", key="candidate")
        st.toggle("Dark mode", value=True, disabled=True)
        st.markdown(
            """
            <div class="iq-alert">
              Add <strong>GEMINI_API_KEY</strong> or <strong>OPENAI_API_KEY</strong> in `.env`
              for live AI generation.
            </div>
            """,
            unsafe_allow_html=True,
        )

    module = importlib.import_module(PAGE_MODULES[selected])
    module.render()


if __name__ == "__main__":
    main()
