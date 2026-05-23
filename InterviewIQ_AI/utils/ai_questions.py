import json
import os
from typing import Dict, List

from dotenv import load_dotenv

load_dotenv()


def _fallback_questions(company: str, role: str, skills: List[str], rounds: int) -> List[Dict[str, str]]:
    skill_text = ", ".join(skills[:4]) if skills else role
    base = [
        ("HR", f"Tell me about yourself and why you want to join {company}."),
        ("HR", "Describe a time you handled pressure or a tight deadline."),
        ("Technical", f"Explain a recent project where you used {skill_text}."),
        ("Technical", f"How would you debug a production issue for a {role} workflow?"),
        ("Follow-up", "What tradeoff did you make in that solution, and what would you improve?"),
        ("HR", "Why should we select you over another candidate with similar skills?"),
        ("Technical", f"What are the most important quality checks for a {role} deliverable?"),
        ("Follow-up", "Can you give a concrete metric that proves your solution worked?")
    ]
    return [
        {"type": qtype, "question": question, "competency": _competency(qtype, role)}
        for qtype, question in base[: max(3, rounds)]
    ]


def _competency(qtype: str, role: str) -> str:
    if qtype == "HR":
        return "Communication and culture fit"
    if qtype == "Follow-up":
        return "Depth, reflection, and ownership"
    return f"{role} technical depth"


def _prompt(company: str, role: str, skills: List[str], rounds: int) -> str:
    return f"""
Create {rounds} interview questions for a {company} {role} mock interview.
Include HR, technical, and follow-up questions. Focus skills: {", ".join(skills)}.
Return strict JSON only as an array of objects with keys: type, question, competency.
No markdown.
""".strip()


def generate_questions(company: str, role: str, skills: List[str], rounds: int = 6) -> List[Dict[str, str]]:
    """Generate interview questions using Gemini/OpenAI, with a deterministic offline fallback."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    prompt = _prompt(company, role, skills, rounds)

    if gemini_key:
        try:
            import google.generativeai as genai

            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(prompt)
            return _parse_questions(response.text, company, role, skills, rounds)
        except Exception:
            pass

    if openai_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=openai_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.55,
            )
            return _parse_questions(response.choices[0].message.content or "", company, role, skills, rounds)
        except Exception:
            pass

    return _fallback_questions(company, role, skills, rounds)


def _parse_questions(raw: str, company: str, role: str, skills: List[str], rounds: int) -> List[Dict[str, str]]:
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        data = json.loads(cleaned)
        questions = []
        for item in data:
            if isinstance(item, dict) and item.get("question"):
                questions.append(
                    {
                        "type": str(item.get("type", "Technical")),
                        "question": str(item["question"]),
                        "competency": str(item.get("competency", _competency(str(item.get("type", "Technical")), role))),
                    }
                )
        return questions[:rounds] or _fallback_questions(company, role, skills, rounds)
    except Exception:
        return _fallback_questions(company, role, skills, rounds)
