import re
from collections import Counter

STOPWORDS = {
    "and","or","the","a","an","to","of","in","for","with","on","is","are",
    "be","as","by","will","from","that","this","you","your","we","our",
    "work","working","experience","years","ability","strong","including"
}

def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", (text or "").lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]

def score_resume_to_job(resume: str, description: str) -> dict:
    resume_terms = set(tokenize(resume))
    job_counts = Counter(tokenize(description))
    # Keep meaningful terms that appear in the JD; unique terms avoid repetition bias.
    required = set(job_counts)
    matched = sorted(resume_terms & required)
    missing = sorted(required - resume_terms)
    score = round((len(matched) / max(len(required), 1)) * 100)
    return {
        "score": score,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "total_keywords": len(required),
    }
