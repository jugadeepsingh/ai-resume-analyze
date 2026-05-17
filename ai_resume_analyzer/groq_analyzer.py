"""
groq_analyzer.py  —  AI analysis via Groq API
All credentials come from config.py (never from the user).
"""

import json
import re
import requests
from config import GROQ_API_KEY, GROQ_MODEL, MAX_RESUME_CHARS

API_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """You are an elite ATS (Applicant Tracking System) resume analyst and executive career coach with 20 years of experience at top-tier recruiting firms (Google, McKinsey, Goldman Sachs level).

Return ONLY a valid JSON object — no markdown, no prose, no backticks, no explanation. Raw JSON only.

Schema (strictly follow this):
{
  "ats_score": <integer 0-100>,
  "score_breakdown": {
    "skills_match": <integer 0-20>,
    "experience": <integer 0-20>,
    "education": <integer 0-20>,
    "formatting": <integer 0-20>,
    "keywords": <integer 0-20>
  },
  "keyword_match_count": <integer>,
  "found_skills": ["skill1", "skill2", ...],
  "missing_skills": ["skill1", "skill2", ...],
  "strengths": ["concise strength statement", ...],
  "suggestions": [
    {
      "title": "<short action title>",
      "detail": "<specific, actionable 1-2 sentence advice>",
      "priority": "<high|medium|low>",
      "category": "<content|format|keywords|skills|experience>"
    }
  ],
  "red_flags": ["critical issue 1", ...],
  "summary": "<3-4 sentence expert assessment>",
  "interview_probability": <integer 0-100>,
  "top_matching_roles": ["role1", "role2", "role3"]
}

Scoring rules:
- ats_score = exact sum of the 5 breakdown scores
- Be strict and honest — average resumes score 45-65
- found_skills: up to 25 specific skills actually present
- missing_skills: 6-12 important skills for the target role that are absent
- strengths: 3-5 genuine resume strengths
- red_flags: 0-4 serious issues (empty array if none)
- interview_probability: realistic chance of getting an interview (0-100)
- top_matching_roles: 3 job titles this resume suits best
"""


def analyze_resume(resume_text: str, job_description: str, job_role: str, experience_level: str) -> dict:
    """Analyze resume using Groq API. Returns structured dict or {'error': '...'}."""

    jd_block = (
        f"\n\n## JOB DESCRIPTION:\n{job_description.strip()[:2000]}"
        if job_description and job_description.strip()
        else "\n\n(No job description provided — analyze for the given role generally.)"
    )

    user_msg = f"""## TARGET ROLE: {job_role}
## EXPERIENCE LEVEL: {experience_level}
{jd_block}

## RESUME:
{resume_text[:MAX_RESUME_CHARS]}

Analyze thoroughly. Return ONLY the JSON object."""

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.25,
        "max_tokens": 2500,
    }

    try:
        resp = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()

        # Strip markdown fences if model adds them
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        return json.loads(raw)

    except requests.exceptions.HTTPError as e:
        code = e.response.status_code if e.response else "?"
        msgs = {
            401: "Invalid Groq API key in config.py — please update it.",
            429: "Groq rate limit hit — wait a moment and retry.",
            503: "Groq service temporarily unavailable — retry shortly.",
        }
        return {"error": msgs.get(code, f"Groq API error {code}: {e}")}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Check your internet and try again."}
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot reach Groq API. Check your internet connection."}
    except json.JSONDecodeError:
        return {"error": "AI returned malformed JSON. Please try again."}
    except Exception as e:
        return {"error": f"Unexpected error: {e}"}
