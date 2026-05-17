import streamlit as st
from groq_analyzer import analyze_resume
from utils import extract_text_from_pdf, score_color, score_grade, score_verdict

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResumeIQ — AI Resume Analyzer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:       #04040a;
  --bg1:      #080812;
  --bg2:      #0e0e1c;
  --bg3:      #141428;
  --border:   rgba(255,255,255,0.07);
  --border2:  rgba(255,255,255,0.12);
  --c1:       #7b61ff;   /* violet */
  --c2:       #00d4ff;   /* cyan   */
  --c3:       #ff6b6b;   /* coral  */
  --c4:       #ffd166;   /* gold   */
  --c5:       #00ffb3;   /* mint   */
  --text:     #f0f0ff;
  --muted:    #6e6e9a;
  --font:     'Outfit', sans-serif;
  --mono:     'JetBrains Mono', monospace;
  --display:  'Bebas Neue', sans-serif;
}

html, body, [class*="css"], .stApp {
  background: var(--bg) !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
}

#MainMenu, footer, header, .stDeployButton { visibility: hidden !important; }
.block-container { padding: 0 2rem 4rem !important; max-width: 1400px !important; }
section[data-testid="stSidebar"] { display: none !important; }

/* ── Noise overlay ── */
.stApp::before {
  content: '';
  position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.03'/%3E%3C/svg%3E");
  background-repeat: repeat;
  opacity: 0.4;
}

/* ── HERO ── */
.hero-wrap {
  position: relative;
  padding: 4rem 0 3rem;
  text-align: center;
  overflow: hidden;
}
.hero-glow {
  position: absolute;
  top: -80px; left: 50%; transform: translateX(-50%);
  width: 700px; height: 400px;
  background: radial-gradient(ellipse, rgba(123,97,255,0.18) 0%, rgba(0,212,255,0.08) 40%, transparent 70%);
  pointer-events: none;
}
.hero-eyebrow {
  display: inline-flex; align-items: center; gap: 8px;
  background: rgba(123,97,255,0.1);
  border: 1px solid rgba(123,97,255,0.3);
  border-radius: 50px;
  padding: 6px 18px;
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--c1);
  margin-bottom: 1.5rem;
}
.hero-eyebrow span { width:6px;height:6px;border-radius:50%;background:var(--c1);animation:pulse 2s infinite; }
@keyframes pulse { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:0.4;transform:scale(0.7)} }

.hero-title {
  font-family: var(--display);
  font-size: clamp(4rem, 9vw, 7.5rem);
  letter-spacing: 4px;
  line-height: 0.95;
  background: linear-gradient(135deg, #ffffff 0%, #b8b0ff 35%, #00d4ff 70%, #00ffb3 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 1.2rem;
}
.hero-sub {
  color: var(--muted);
  font-size: 1.05rem;
  font-weight: 300;
  max-width: 480px;
  margin: 0 auto 2.5rem;
  line-height: 1.75;
  letter-spacing: 0.3px;
}
.hero-stats {
  display: flex; justify-content: center; gap: 3rem;
  margin-bottom: 0;
}
.hero-stat { text-align: center; }
.hero-stat .num {
  font-family: var(--display);
  font-size: 2rem;
  letter-spacing: 2px;
  color: var(--c2);
  display: block;
}
.hero-stat .lbl { font-size: 0.72rem; letter-spacing: 2px; text-transform: uppercase; color: var(--muted); }

/* ── GRID LAYOUT ── */
.main-grid {
  display: grid;
  grid-template-columns: 420px 1fr;
  gap: 1.5rem;
  align-items: start;
}

/* ── GLASS CARD ── */
.card {
  background: linear-gradient(145deg, rgba(255,255,255,0.035), rgba(255,255,255,0.01));
  border: 1px solid var(--border2);
  border-radius: 20px;
  padding: 1.8rem;
  backdrop-filter: blur(12px);
  position: relative;
  overflow: hidden;
}
.card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(123,97,255,0.5), rgba(0,212,255,0.5), transparent);
}
.card-title {
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 2.5px;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 1.2rem;
  display: flex;
  align-items: center;
  gap: 8px;
}
.card-title::before {
  content: '';
  display: inline-block;
  width: 3px; height: 14px;
  border-radius: 2px;
  background: linear-gradient(var(--c1), var(--c2));
}

/* ── UPLOAD STATUS ── */
.file-status {
  background: rgba(0,255,179,0.06);
  border: 1px solid rgba(0,255,179,0.2);
  border-radius: 12px;
  padding: 0.9rem 1.1rem;
  display: flex; align-items: center; gap: 10px;
  font-size: 0.85rem;
  color: var(--c5);
  margin-top: 0.8rem;
}
.file-status .dot { width:8px;height:8px;border-radius:50%;background:var(--c5);flex-shrink:0;
  box-shadow:0 0 8px var(--c5); }

/* ── SCORE RING ── */
.score-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1rem 0;
}
.score-ring-svg { filter: drop-shadow(0 0 20px rgba(123,97,255,0.4)); }
.score-center {
  font-family: var(--display);
  font-size: 3.2rem;
  letter-spacing: 2px;
  line-height: 1;
}
.score-grade-badge {
  display: inline-block;
  background: rgba(123,97,255,0.15);
  border: 1px solid rgba(123,97,255,0.35);
  border-radius: 8px;
  padding: 3px 12px;
  font-family: var(--mono);
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--c1);
  margin-top: 6px;
}

/* ── METRIC TILES ── */
.metric-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1.5rem 0; }
.metric-tile {
  background: rgba(255,255,255,0.03);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.1rem 0.8rem;
  text-align: center;
  position: relative;
  overflow: hidden;
  transition: border-color 0.3s, transform 0.3s;
}
.metric-tile:hover { border-color: var(--border2); transform: translateY(-2px); }
.metric-tile::after {
  content: '';
  position: absolute;
  bottom: 0; left: 0; right: 0; height: 2px;
}
.metric-tile.violet::after { background: linear-gradient(90deg, var(--c1), transparent); }
.metric-tile.cyan::after   { background: linear-gradient(90deg, var(--c2), transparent); }
.metric-tile.coral::after  { background: linear-gradient(90deg, var(--c3), transparent); }
.metric-tile.gold::after   { background: linear-gradient(90deg, var(--c4), transparent); }
.metric-val {
  font-family: var(--display);
  font-size: 2.2rem;
  letter-spacing: 2px;
  line-height: 1;
}
.metric-lbl { font-size: 0.68rem; letter-spacing: 2px; text-transform: uppercase; color: var(--muted); margin-top: 4px; }

/* ── BREAKDOWN BARS ── */
.breakdown-row { margin-bottom: 0.9rem; }
.breakdown-header { display: flex; justify-content: space-between; margin-bottom: 5px; }
.breakdown-name { font-size: 0.83rem; font-weight: 500; }
.breakdown-val { font-family: var(--mono); font-size: 0.78rem; color: var(--muted); }
.bar-track {
  height: 5px;
  background: rgba(255,255,255,0.06);
  border-radius: 50px;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  border-radius: 50px;
  transition: width 1s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* ── SKILL PILLS ── */
.pills-wrap { display: flex; flex-wrap: wrap; gap: 6px; }
.pill {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 12px;
  border-radius: 50px;
  font-size: 0.78rem;
  font-weight: 500;
  border: 1px solid;
  white-space: nowrap;
}
.pill-found { background: rgba(0,255,179,0.07); border-color: rgba(0,255,179,0.25); color: var(--c5); }
.pill-missing { background: rgba(255,107,107,0.07); border-color: rgba(255,107,107,0.25); color: var(--c3); }
.pill-role { background: rgba(0,212,255,0.07); border-color: rgba(0,212,255,0.25); color: var(--c2); }

/* ── SUGGESTION ITEMS ── */
.suggestion {
  display: flex;
  gap: 12px;
  padding: 1rem 1.1rem;
  border-radius: 12px;
  margin-bottom: 0.7rem;
  border: 1px solid;
  transition: transform 0.2s;
}
.suggestion:hover { transform: translateX(3px); }
.suggestion.high   { background: rgba(255,107,107,0.05); border-color: rgba(255,107,107,0.2); }
.suggestion.medium { background: rgba(255,209,102,0.05); border-color: rgba(255,209,102,0.2); }
.suggestion.low    { background: rgba(0,255,179,0.05);   border-color: rgba(0,255,179,0.2);   }
.sug-icon { font-size: 1.1rem; flex-shrink: 0; margin-top: 2px; }
.sug-title { font-size: 0.88rem; font-weight: 600; margin-bottom: 3px; }
.sug-detail { font-size: 0.82rem; color: var(--muted); line-height: 1.55; }
.sug-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  margin-left: 8px;
  vertical-align: middle;
}
.badge-high   { background: rgba(255,107,107,0.15); color: var(--c3); }
.badge-medium { background: rgba(255,209,102,0.15); color: var(--c4); }
.badge-low    { background: rgba(0,255,179,0.15);   color: var(--c5); }

/* ── RED FLAGS ── */
.red-flag {
  background: rgba(255,107,107,0.07);
  border: 1px solid rgba(255,107,107,0.2);
  border-radius: 10px;
  padding: 0.75rem 1rem;
  margin-bottom: 0.5rem;
  font-size: 0.84rem;
  color: #ffaaaa;
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

/* ── STRENGTH ITEMS ── */
.strength-item {
  background: rgba(0,255,179,0.04);
  border: 1px solid rgba(0,255,179,0.15);
  border-radius: 10px;
  padding: 0.7rem 1rem;
  margin-bottom: 0.5rem;
  font-size: 0.84rem;
  color: #aaffdf;
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

/* ── INTERVIEW METER ── */
.interview-meter {
  background: rgba(255,255,255,0.04);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.2rem 1.4rem;
}
.interview-num {
  font-family: var(--display);
  font-size: 3.5rem;
  letter-spacing: 2px;
  line-height: 1;
  background: linear-gradient(135deg, var(--c1), var(--c2));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* ── SUMMARY BOX ── */
.summary-box {
  background: linear-gradient(135deg, rgba(123,97,255,0.06), rgba(0,212,255,0.04));
  border: 1px solid rgba(123,97,255,0.2);
  border-radius: 16px;
  padding: 1.4rem 1.6rem;
  font-size: 0.92rem;
  line-height: 1.8;
  color: #d0d0f0;
  font-style: italic;
}

/* ── DIVIDER ── */
.divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border2), transparent);
  margin: 1.5rem 0;
}

/* ── SECTION LABEL ── */
.section-label {
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 1rem;
  margin-top: 1.5rem;
}

/* ── STREAMLIT OVERRIDES ── */
.stFileUploader > div { background: transparent !important; border: none !important; padding: 0 !important; }
div[data-testid="stFileUploader"] section {
  background: rgba(255,255,255,0.02) !important;
  border: 1px dashed rgba(123,97,255,0.3) !important;
  border-radius: 14px !important;
  transition: border-color 0.3s !important;
}
div[data-testid="stFileUploader"] section:hover { border-color: rgba(123,97,255,0.6) !important; }
div[data-testid="stFileUploader"] section > div { color: var(--muted) !important; font-size: 0.88rem !important; }

.stTextArea textarea {
  background: rgba(255,255,255,0.03) !important;
  border: 1px solid rgba(255,255,255,0.08) !important;
  border-radius: 12px !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
  font-size: 0.88rem !important;
  resize: vertical !important;
}
.stTextArea textarea:focus { border-color: rgba(123,97,255,0.5) !important; box-shadow: 0 0 0 2px rgba(123,97,255,0.1) !important; }

.stSelectbox > div > div {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid rgba(255,255,255,0.08) !important;
  border-radius: 10px !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
}

.stButton > button {
  background: linear-gradient(135deg, var(--c1) 0%, #5b3fff 50%, var(--c2) 100%) !important;
  background-size: 200% 200% !important;
  animation: gradshift 4s ease infinite !important;
  color: white !important;
  border: none !important;
  border-radius: 12px !important;
  font-family: var(--display) !important;
  font-size: 1.1rem !important;
  letter-spacing: 3px !important;
  padding: 0.75rem 2rem !important;
  width: 100% !important;
  transition: transform 0.2s, box-shadow 0.2s !important;
  box-shadow: 0 4px 24px rgba(123,97,255,0.35) !important;
}
@keyframes gradshift {
  0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%}
}
.stButton > button:hover {
  transform: translateY(-3px) scale(1.01) !important;
  box-shadow: 0 8px 36px rgba(123,97,255,0.55) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

div[data-testid="stExpander"] {
  background: rgba(255,255,255,0.02) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
}
.stSpinner > div { border-top-color: var(--c1) !important; }
label[data-testid="stWidgetLabel"] { color: var(--muted) !important; font-size: 0.78rem !important; letter-spacing: 1.5px !important; text-transform: uppercase !important; }
</style>
""", unsafe_allow_html=True)


# ── HERO ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrap">
  <div class="hero-glow"></div>
  <div class="hero-eyebrow"><span></span>Powered by Groq × Llama 3.3</div>
  <div class="hero-title">RESUME IQ</div>
  <p class="hero-sub">Upload your resume and get a deep ATS audit, skills gap report, and expert-level improvement roadmap — in seconds.</p>
  <div class="hero-stats">
    <div class="hero-stat"><span class="num">100</span><span class="lbl">Point Scale</span></div>
    <div class="hero-stat"><span class="num">5</span><span class="lbl">Dimensions</span></div>
    <div class="hero-stat"><span class="num">AI</span><span class="lbl">Powered</span></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── INPUTS ────────────────────────────────────────────────────────────────────
col_input, col_results = st.columns([420, 700], gap="large")

with col_input:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Upload Resume</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "PDF only", type=["pdf"], label_visibility="collapsed"
    )
    if uploaded_file:
        st.markdown(f"""
        <div class="file-status">
          <div class="dot"></div>
          <div>
            <strong>{uploaded_file.name}</strong><br>
            <span style="opacity:0.6;font-size:0.78rem;">{uploaded_file.size/1024:.1f} KB · PDF</span>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Target Role</div>', unsafe_allow_html=True)

    job_role = st.selectbox("Role", [
        "Software Engineer", "Data Scientist", "Machine Learning Engineer",
        "Frontend Developer", "Backend Developer", "Full Stack Developer",
        "DevOps / SRE Engineer", "Product Manager", "Data Analyst",
        "Cloud Architect", "Cybersecurity Analyst", "AI/ML Researcher",
        "Android Developer", "iOS Developer", "Business Analyst", "Other"
    ], label_visibility="collapsed")

    experience_level = st.selectbox("Level", [
        "Entry Level (0–2 yrs)", "Mid Level (2–5 yrs)",
        "Senior (5–10 yrs)", "Lead / Principal (10+ yrs)"
    ], label_visibility="collapsed")

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Job Description (optional)</div>', unsafe_allow_html=True)

    job_description = st.text_area(
        "JD", height=150,
        placeholder="Paste job posting for a tailored ATS score and targeted gap analysis...",
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    analyze_btn = st.button("⚡  ANALYZE RESUME")
    st.markdown('</div>', unsafe_allow_html=True)

# ── RESULTS PANEL ─────────────────────────────────────────────────────────────
with col_results:
    if not uploaded_file and not analyze_btn:
        st.markdown("""
        <div class="card" style="min-height:500px;display:flex;flex-direction:column;
        align-items:center;justify-content:center;text-align:center;gap:1rem;">
          <div style="font-size:4rem;filter:grayscale(0.3);">📊</div>
          <div style="font-family:'Bebas Neue',sans-serif;font-size:1.8rem;letter-spacing:3px;
          color:rgba(255,255,255,0.25);">YOUR ANALYSIS APPEARS HERE</div>
          <div style="color:var(--muted);font-size:0.85rem;max-width:300px;line-height:1.7;">
          Upload your resume PDF, configure your target role, and hit Analyze.
          </div>
        </div>
        """, unsafe_allow_html=True)

# ── RUN ANALYSIS ──────────────────────────────────────────────────────────────
if analyze_btn:
    if not uploaded_file:
        with col_results:
            st.error("📄 Please upload a resume PDF first.")
    else:
        with col_results:
            with st.spinner("Extracting resume text…"):
                resume_text = extract_text_from_pdf(uploaded_file)

            if not resume_text.strip():
                st.error("❌ Could not extract text — your PDF may be image-only (scanned). Use a text-based PDF.")
            else:
                with st.spinner("Analyzing with Groq AI · Llama 3.3 70B…"):
                    result = analyze_resume(
                        resume_text=resume_text,
                        job_description=job_description,
                        job_role=job_role,
                        experience_level=experience_level,
                    )

                if "error" in result:
                    st.error(f"❌ {result['error']}")
                else:
                    score         = result.get("ats_score", 0)
                    breakdown     = result.get("score_breakdown", {})
                    found_skills  = result.get("found_skills", [])
                    missing_skills= result.get("missing_skills", [])
                    suggestions   = result.get("suggestions", [])
                    strengths     = result.get("strengths", [])
                    red_flags     = result.get("red_flags", [])
                    summary       = result.get("summary", "")
                    interview_p   = result.get("interview_probability", 0)
                    top_roles     = result.get("top_matching_roles", [])
                    kw_count      = result.get("keyword_match_count", 0)
                    col_clr       = score_color(score)
                    grade         = score_grade(score)
                    verdict       = score_verdict(score)

                    # ── Row 1: Score ring + Metric tiles ───────────────────
                    r1a, r1b = st.columns([1, 2], gap="medium")

                    with r1a:
                        # SVG ring
                        circ = 2 * 3.14159 * 54
                        offset = circ * (1 - score / 100)
                        st.markdown(f"""
                        <div class="card" style="text-align:center;padding:2rem 1rem;">
                          <div class="card-title" style="justify-content:center;">ATS Score</div>
                          <div class="score-wrap">
                            <svg class="score-ring-svg" width="140" height="140" viewBox="0 0 140 140">
                              <circle cx="70" cy="70" r="54" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="10"/>
                              <circle cx="70" cy="70" r="54" fill="none"
                                stroke="url(#rg)" stroke-width="10"
                                stroke-linecap="round"
                                stroke-dasharray="{circ:.1f}"
                                stroke-dashoffset="{offset:.1f}"
                                transform="rotate(-90 70 70)"/>
                              <defs>
                                <linearGradient id="rg" x1="0%" y1="0%" x2="100%" y2="0%">
                                  <stop offset="0%" stop-color="#7b61ff"/>
                                  <stop offset="100%" stop-color="#00d4ff"/>
                                </linearGradient>
                              </defs>
                              <text x="70" y="65" text-anchor="middle"
                                font-family="Bebas Neue,sans-serif" font-size="30"
                                fill="{col_clr}" letter-spacing="2">{score}</text>
                              <text x="70" y="82" text-anchor="middle"
                                font-family="Outfit,sans-serif" font-size="9"
                                fill="#6e6e9a" letter-spacing="1">OUT OF 100</text>
                            </svg>
                            <div class="score-grade-badge">{grade} · {verdict}</div>
                          </div>
                          <div class="divider"></div>
                          <div style="font-size:0.72rem;color:var(--muted);letter-spacing:1px;">INTERVIEW PROBABILITY</div>
                          <div style="font-family:'Bebas Neue',sans-serif;font-size:2.4rem;
                          letter-spacing:2px;color:{'#00ffb3' if interview_p>=60 else '#ffd166' if interview_p>=40 else '#ff6b6b'}">
                            {interview_p}%
                          </div>
                        </div>
                        """, unsafe_allow_html=True)

                    with r1b:
                        st.markdown('<div class="card">', unsafe_allow_html=True)
                        st.markdown('<div class="card-title">Score Breakdown</div>', unsafe_allow_html=True)

                        cats = [
                            ("Skills Match", breakdown.get("skills_match", 0), "#7b61ff"),
                            ("Experience",   breakdown.get("experience", 0),   "#00d4ff"),
                            ("Education",    breakdown.get("education", 0),    "#00ffb3"),
                            ("Formatting",   breakdown.get("formatting", 0),   "#ffd166"),
                            ("Keywords",     breakdown.get("keywords", 0),     "#ff6b6b"),
                        ]
                        for name, val, color in cats:
                            pct = (val / 20) * 100
                            st.markdown(f"""
                            <div class="breakdown-row">
                              <div class="breakdown-header">
                                <span class="breakdown-name">{name}</span>
                                <span class="breakdown-val">{val} / 20</span>
                              </div>
                              <div class="bar-track">
                                <div class="bar-fill" style="width:{pct}%;background:{color};"></div>
                              </div>
                            </div>
                            """, unsafe_allow_html=True)

                        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                        st.markdown('<div class="card-title">Best Matching Roles</div>', unsafe_allow_html=True)
                        pills = " ".join([f'<span class="pill pill-role">🎯 {r}</span>' for r in top_roles])
                        st.markdown(f'<div class="pills-wrap">{pills}</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

                    # ── Row 2: Metrics ─────────────────────────────────────
                    st.markdown(f"""
                    <div class="metric-row">
                      <div class="metric-tile violet">
                        <div class="metric-val" style="color:var(--c1);">{kw_count}</div>
                        <div class="metric-lbl">Keywords Matched</div>
                      </div>
                      <div class="metric-tile cyan">
                        <div class="metric-val" style="color:var(--c2);">{len(found_skills)}</div>
                        <div class="metric-lbl">Skills Found</div>
                      </div>
                      <div class="metric-tile coral">
                        <div class="metric-val" style="color:var(--c3);">{len(missing_skills)}</div>
                        <div class="metric-lbl">Skills Missing</div>
                      </div>
                      <div class="metric-tile gold">
                        <div class="metric-val" style="color:var(--c4);">{len(suggestions)}</div>
                        <div class="metric-lbl">Suggestions</div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # ── Row 3: Skills ──────────────────────────────────────
                    sk1, sk2 = st.columns(2, gap="medium")
                    with sk1:
                        st.markdown('<div class="card">', unsafe_allow_html=True)
                        st.markdown('<div class="card-title">Skills Found</div>', unsafe_allow_html=True)
                        if found_skills:
                            pills = " ".join([f'<span class="pill pill-found">✓ {s}</span>' for s in found_skills])
                            st.markdown(f'<div class="pills-wrap">{pills}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<p style="color:var(--muted);font-size:0.85rem;">No recognizable skills detected.</p>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

                    with sk2:
                        st.markdown('<div class="card">', unsafe_allow_html=True)
                        st.markdown('<div class="card-title">Missing Skills</div>', unsafe_allow_html=True)
                        if missing_skills:
                            pills = " ".join([f'<span class="pill pill-missing">✕ {s}</span>' for s in missing_skills])
                            st.markdown(f'<div class="pills-wrap">{pills}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<p style="color:var(--c5);font-size:0.85rem;">✓ No critical skills missing.</p>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

                    # ── Row 4: Strengths + Red Flags ───────────────────────
                    if strengths or red_flags:
                        sf1, sf2 = st.columns(2, gap="medium")
                        with sf1:
                            if strengths:
                                st.markdown('<div class="card">', unsafe_allow_html=True)
                                st.markdown('<div class="card-title">Strengths</div>', unsafe_allow_html=True)
                                for s in strengths:
                                    st.markdown(f'<div class="strength-item"><span>✦</span>{s}</div>', unsafe_allow_html=True)
                                st.markdown('</div>', unsafe_allow_html=True)

                        with sf2:
                            if red_flags:
                                st.markdown('<div class="card">', unsafe_allow_html=True)
                                st.markdown('<div class="card-title">Red Flags</div>', unsafe_allow_html=True)
                                for r in red_flags:
                                    st.markdown(f'<div class="red-flag"><span>⚠</span>{r}</div>', unsafe_allow_html=True)
                                st.markdown('</div>', unsafe_allow_html=True)

                    # ── Row 5: Suggestions ─────────────────────────────────
                    st.markdown('<div class="card">', unsafe_allow_html=True)
                    st.markdown('<div class="card-title">Improvement Roadmap</div>', unsafe_allow_html=True)
                    for sg in suggestions:
                        pri = sg.get("priority", "medium").lower()
                        icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(pri, "🔵")
                        badge_cls = f"badge-{pri}"
                        cat = sg.get("category", "").upper()
                        st.markdown(f"""
                        <div class="suggestion {pri}">
                          <div class="sug-icon">{icon}</div>
                          <div>
                            <div class="sug-title">
                              {sg.get('title', '')}
                              <span class="sug-badge {badge_cls}">{pri}</span>
                              {'<span class="sug-badge" style="background:rgba(0,212,255,0.1);color:var(--c2);">' + cat + '</span>' if cat else ''}
                            </div>
                            <div class="sug-detail">{sg.get('detail', '')}</div>
                          </div>
                        </div>
                        """, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    # ── Row 6: AI Summary ──────────────────────────────────
                    if summary:
                        st.markdown(f"""
                        <div class="card">
                          <div class="card-title">AI Expert Summary</div>
                          <div class="summary-box">"{summary}"</div>
                        </div>
                        """, unsafe_allow_html=True)

                    # ── Extracted text ─────────────────────────────────────
                    with st.expander("🔍 Extracted Resume Text"):
                        st.code(resume_text[:3000] + ("…" if len(resume_text) > 3000 else ""), language=None)
