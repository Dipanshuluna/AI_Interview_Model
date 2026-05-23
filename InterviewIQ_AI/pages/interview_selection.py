import json
from pathlib import Path

import streamlit as st

from utils.ai_questions import generate_questions


ROOT = Path(__file__).resolve().parents[1]


def load_json(name: str):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def render() -> None:
    st.markdown(
        """
        <div class="iq-page-head">
          <div>
            <div class="iq-kicker">Build your round</div>
            <h1>Interview Selection</h1>
          </div>
          <span class="iq-muted">Pick a company track, tune the role, and generate a realistic interview.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    companies = load_json("companies.json")
    skills_by_role = load_json("role_skills.json")

    left, right = st.columns([0.7, 0.3])
    with right:
        st.markdown("<div class='iq-card'><h3>Filters</h3><p class='iq-muted'>Find the right interview track faster.</p>", unsafe_allow_html=True)
        search = st.text_input("Search companies", placeholder="Amazon, Google, Deloitte")
        difficulty = st.selectbox("Difficulty", ["All", "Beginner", "Intermediate", "Advanced"])
        role_filter = st.selectbox("Role filter", ["All"] + list(skills_by_role.keys()))
        st.markdown("</div>", unsafe_allow_html=True)

    filtered = []
    for company in companies:
        if search and search.lower() not in company["name"].lower():
            continue
        if difficulty != "All" and company["difficulty"] != difficulty:
            continue
        if role_filter != "All" and role_filter not in company["roles"]:
            continue
        filtered.append(company)

    with left:
        st.markdown("<div class='iq-kicker'>Company Cards</div>", unsafe_allow_html=True)
        cols = st.columns(2)
        for index, company in enumerate(filtered):
            with cols[index % 2]:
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
                if st.button(f"Select {company['name']}", key=f"company-{company['name']}"):
                    st.session_state.selected_company = company["name"]
                    st.session_state.selected_role = company["roles"][0]
                    st.success(f"Selected {company['name']}")

    st.divider()
    st.markdown(
        """
        <div class="iq-page-head">
          <div>
            <div class="iq-kicker">Configuration</div>
            <h1>Generate Interview</h1>
          </div>
          <span class="iq-muted">Questions adapt to the selected company and role skills.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    company_names = [company["name"] for company in companies]
    c1, c2, c3 = st.columns([0.36, 0.36, 0.28])
    with c1:
        company = st.selectbox("Company", company_names, index=company_names.index(st.session_state.selected_company))
    selected_company = next(item for item in companies if item["name"] == company)
    with c2:
        role = st.selectbox("Role", selected_company["roles"])
    with c3:
        rounds = st.slider("Questions", 3, 8, 6)

    skills = skills_by_role.get(role, [])
    skill_chips = "".join(f"<span class='iq-chip'>{skill}</span>" for skill in skills)
    st.markdown(f"<div class='iq-card'><strong>Focus skills</strong><br>{skill_chips}</div>", unsafe_allow_html=True)

    if st.button("Generate Interview", type="primary"):
        with st.spinner("Generating role-specific questions..."):
            st.session_state.selected_company = company
            st.session_state.selected_role = role
            st.session_state.questions = generate_questions(company, role, skills, rounds)
            st.session_state.answers = [""] * len(st.session_state.questions)
            st.session_state.behavior_samples = []
        st.success("Interview generated. Open Live Interview from the sidebar.")
        for idx, item in enumerate(st.session_state.questions, 1):
            st.markdown(
                f"""
                <div class="iq-question">
                  <span class="iq-chip iq-chip-warm">{item['type']}</span>
                  <strong>Q{idx}</strong>
                  <p>{item['question']}</p>
                  <span class="iq-muted">{item['competency']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
