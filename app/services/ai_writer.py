import os

def _local_cover_letter(profile: str, job: dict) -> str:
    skills = ", ".join((profile or "").split()[:12])
    return f"""Dear Hiring Team,

I am interested in the {job.get('role','')} opportunity at {job.get('company','your organization')}.
My background includes {skills or '[add your relevant skills]'}.

I would welcome the opportunity to discuss how my verified experience can contribute to
your team. I have tailored this note to the role and can provide further details about
relevant projects and outcomes.

Regards,
[Your Name]
"""

def generate_text(prompt: str, fallback: str) -> str:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        return fallback
    try:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role":"system","content":
                 "You are a careful career-writing assistant. Never invent facts, skills, metrics, employers, dates, or credentials. Use placeholders for unknown facts."},
                {"role":"user","content":prompt}
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content or fallback
    except Exception as exc:
        return fallback + f"\n\n[AI provider unavailable: {type(exc).__name__}. Using local template.]"

def cover_letter(profile: str, job: dict) -> str:
    fallback = _local_cover_letter(profile, job)
    prompt = f"""Draft a concise, truthful cover letter. Use only facts from the candidate profile.
Candidate profile:
{profile[:8000]}
Job:
Company: {job.get('company')}
Role: {job.get('role')}
Description: {job.get('description','')[:5000]}
Use placeholders for missing name/contact details."""
    return generate_text(prompt, fallback)

def resume_suggestions(profile: str, job: dict) -> str:
    fallback = (
        "Tailoring checklist:\n"
        "- Move the most relevant, already-true skills near the top.\n"
        "- Reorder existing experience bullets to match this role.\n"
        "- Add measurable outcomes only when you can verify them.\n"
        "- Include missing JD keywords only where your experience supports them.\n"
        "- Keep dates, employers, education and certifications accurate."
    )
    prompt = f"""Suggest a truthful, JD-specific resume summary and bullet rewrites.
Do not add experience or skills that are not in the profile. Mark unsupported requirements
as gaps rather than claiming them.
PROFILE:
{profile[:8000]}
JOB:
{job.get('company')} - {job.get('role')}
{job.get('description','')[:5000]}"""
    return generate_text(prompt, fallback)
