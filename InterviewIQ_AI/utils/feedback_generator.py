import os
from typing import Dict, List

from dotenv import load_dotenv

load_dotenv()


def _fallback_feedback(company: str, role: str, transcript: str, scores: Dict[str, float], speech: Dict[str, object]) -> Dict[str, List[str]]:
    strengths = []
    weaknesses = []
    suggestions = []

    if scores.get("Communication", 0) >= 70:
        strengths.append("Your communication pace and answer structure were clear enough for an interview setting.")
    else:
        weaknesses.append("Your answer delivery needs tighter pacing and clearer sentence structure.")

    if scores.get("Confidence", 0) >= 70:
        strengths.append("Your camera presence shows confidence and readiness.")
    else:
        weaknesses.append("Camera-facing confidence can improve through more consistent eye contact and steadier framing.")

    if scores.get("Posture", 0) >= 70:
        strengths.append("Your posture appeared professional and composed.")
    else:
        weaknesses.append("Posture consistency was below ideal; sit upright and keep shoulders level.")

    if speech.get("filler_count", 0):
        weaknesses.append(f"You used {speech['filler_count']} filler words, which can reduce perceived confidence.")
        suggestions.append("Pause silently for one second instead of using filler words.")

    if len(transcript.split()) < 60:
        suggestions.append("Use the STAR method for HR answers and add measurable outcomes to technical examples.")

    suggestions.extend(
        [
            f"Prepare two {company}-specific examples that connect your experience to the {role} role.",
            "For technical questions, state assumptions, explain tradeoffs, and end with complexity or impact.",
            "Record one practice answer daily and track filler count, eye contact, and answer length.",
        ]
    )

    return {
        "strengths": strengths or ["You completed the interview flow and gave analyzable responses."],
        "weaknesses": weaknesses or ["Add more role-specific metrics to make strong answers even more persuasive."],
        "suggestions": suggestions,
    }


def generate_feedback(company: str, role: str, transcript: str, scores: Dict[str, float], speech: Dict[str, object]) -> Dict[str, List[str]]:
    prompt = f"""
You are an interview coach. Give concise feedback for a {company} {role} mock interview.
Scores: {scores}
Speech analysis: {speech}
Transcript: {transcript[:4000]}
Return JSON with arrays: strengths, weaknesses, suggestions.
""".strip()

    if os.getenv("GEMINI_API_KEY"):
        try:
            import json
            import google.generativeai as genai

            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            model = genai.GenerativeModel("gemini-1.5-flash")
            result = model.generate_content(prompt)
            return json.loads(result.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip())
        except Exception:
            pass

    if os.getenv("OPENAI_API_KEY"):
        try:
            import json
            from openai import OpenAI

            client = OpenAI()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4,
            )
            return json.loads((response.choices[0].message.content or "{}").strip())
        except Exception:
            pass

    return _fallback_feedback(company, role, transcript, scores, speech)
