"""utils.py — PDF extraction and helpers"""
import re
import fitz  # PyMuPDF


def extract_text_from_pdf(uploaded_file) -> str:
    try:
        pdf_bytes = uploaded_file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        pages = [page.get_text("text") for page in doc]
        doc.close()
        text = "\n".join(pages)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]{2,}", " ", text)
        return text.strip()
    except Exception:
        return ""


def score_color(score: int) -> str:
    if score >= 75: return "#00ffb3"
    if score >= 55: return "#ffd166"
    return "#ff6b6b"


def score_grade(score: int) -> str:
    if score >= 85: return "A+"
    if score >= 75: return "A"
    if score >= 65: return "B+"
    if score >= 55: return "B"
    if score >= 45: return "C"
    return "D"


def score_verdict(score: int) -> str:
    if score >= 80: return "Excellent — ATS Ready"
    if score >= 65: return "Good — Minor Tweaks Needed"
    if score >= 50: return "Average — Needs Improvement"
    if score >= 35: return "Below Average — Major Gaps"
    return "Poor — Rework Required"
