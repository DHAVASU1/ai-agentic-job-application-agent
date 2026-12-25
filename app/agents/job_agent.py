from app.services.matching import score_resume_to_job
from app.services.ai_writer import cover_letter, resume_suggestions

class JobApplicationAgent:
    """Small orchestration layer for matching and drafting; user approves all actions."""
    def evaluate(self, resume_text: str, job: dict) -> dict:
        return score_resume_to_job(resume_text, job.get("description", ""))

    def draft_cover_letter(self, resume_text: str, job: dict) -> str:
        return cover_letter(resume_text, job)

    def tailor_resume(self, resume_text: str, job: dict) -> str:
        return resume_suggestions(resume_text, job)
