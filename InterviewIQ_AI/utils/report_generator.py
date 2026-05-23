from pathlib import Path
from typing import Dict

from fpdf import FPDF


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"


class InterviewReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "InterviewIQ AI Mock Interview Report", ln=True, align="C")
        self.ln(3)

    def section(self, title: str):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(255, 122, 26)
        self.cell(0, 8, title, ln=True)
        self.set_text_color(0, 0, 0)


def build_pdf_report(session: Dict[str, object]) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / f"{session.get('id', 'interview_report')}.pdf"

    pdf = InterviewReport()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, f"Candidate: {session.get('candidate', 'Candidate')}")
    pdf.multi_cell(0, 6, f"Company: {session.get('company', '-')}")
    pdf.multi_cell(0, 6, f"Role: {session.get('role', '-')}")
    pdf.multi_cell(0, 6, f"Created: {session.get('created_at', '-')}")

    pdf.section("Scores")
    scores = session.get("scores", {})
    for key, value in scores.items():
        pdf.multi_cell(0, 6, f"{key}: {value}/100")
    pdf.ln(2)
    x = pdf.get_x()
    for key, value in scores.items():
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(35, 6, str(key), border=0)
        pdf.set_fill_color(230, 236, 245)
        pdf.rect(x + 38, pdf.get_y() + 1, 100, 4, "F")
        pdf.set_fill_color(255, 122, 26)
        pdf.rect(x + 38, pdf.get_y() + 1, max(1, float(value)), 4, "F")
        pdf.cell(0, 6, f"{value}", ln=True)

    pdf.section("Speech Analysis")
    speech = session.get("speech", {})
    pdf.multi_cell(0, 6, f"Words: {speech.get('word_count', 0)}")
    pdf.multi_cell(0, 6, f"Speaking speed: {speech.get('wpm', 0)} WPM")
    pdf.multi_cell(0, 6, f"Filler words: {speech.get('filler_count', 0)}")

    pdf.section("Feedback")
    feedback = session.get("feedback", {})
    for group in ["strengths", "weaknesses", "suggestions"]:
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(0, 6, group.title())
        pdf.set_font("Helvetica", "", 10)
        for item in feedback.get(group, []):
            pdf.multi_cell(0, 6, f"- {item}")

    pdf.section("Transcript")
    transcript = session.get("transcript", "No transcript captured.")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, str(transcript)[:7000])

    pdf.output(str(report_path))
    return report_path
