# ⚡ ResumeIQ — AI Resume Analyzer

A production-grade AI resume analyzer built with **Streamlit + PyMuPDF + Groq API**.

---

## 🚀 Setup (3 steps)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Groq API key
Open `config.py` and replace the placeholder:
```python
GROQ_API_KEY = "gsk_YOUR_GROQ_API_KEY_HERE"
```
Get a free key at → https://console.groq.com (30 seconds, no credit card)

### 3. Run
```bash
streamlit run app.py
```
Opens at **http://localhost:8501**

---

## 📁 File Structure
```
ai_resume_analyzer/
├── app.py              ← Streamlit UI (advanced dark design)
├── groq_analyzer.py    ← Groq API logic (uses config.py key only)
├── config.py           ← 🔑 PUT YOUR API KEY HERE
├── utils.py            ← PDF extraction (PyMuPDF)
├── requirements.txt
└── README.md
```

---

## ✨ Features
- ATS Score (0–100) with SVG ring visualization
- 5-dimension score breakdown with animated bars
- Found skills (green) + Missing skills (red) pills
- Interview probability percentage
- Top 3 matching job roles
- Strengths + Red flags
- Prioritized improvement roadmap (High/Medium/Low)
- AI expert summary paragraph
- No API key in UI — fully backend-managed

---

## Score Breakdown
| Dimension | Max | What's measured |
|---|---|---|
| Skills Match | 20 | Tech + soft skills presence |
| Experience | 20 | Relevance, metrics, tenure |
| Education | 20 | Degree match |
| Formatting | 20 | ATS structure, sections |
| Keywords | 20 | JD keyword coverage |
