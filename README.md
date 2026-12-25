# AI Agentic Job Application Automation System

An open-source portfolio project that helps job seekers discover opportunities, score job descriptions against a resume, draft tailored resumes and cover letters, track applications, and prepare follow-ups.

> **Human-in-the-loop by design:** this starter project does not scrape LinkedIn/Indeed, bypass CAPTCHAs, or silently submit applications. Import jobs from permitted sources or add them manually. Review every generated document and application answer. Final submission remains a user action.

![Project overview](assets/project-overview.png)

## Features

- Job intake from CSV or manual entry (easy to connect approved job APIs later)
- Resume/JD matching with transparent keyword coverage and an optional LLM explanation
- Tailored resume bullet suggestions and cover-letter drafts
- SQLite application tracker with status history
- Follow-up date suggestions and downloadable CSV
- Streamlit dashboard and sample dataset
- Optional OpenAI-compatible API integration
- Tests for matching and tracking logic

## Screenshots / visuals

See `assets/project-overview.png` and `assets/workflow-architecture.png`.

## Quick start

### 1. Requirements
- Python 3.10+
- Optional: OpenAI API key for AI-generated drafts

### 2. Install
```bash
git clone https://github.com/YOUR_USERNAME/ai-agentic-job-application-agent.git
cd ai-agentic-job-application-agent
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure
```bash
cp .env.example .env
```
Add your key to `.env` only if you want LLM-powered drafts. Never commit `.env`.

### 4. Run
```bash
streamlit run app/main.py
```
Open the local URL printed by Streamlit.

### 5. Try the demo
- Open **Job Search & Match**
- Upload `data/sample_jobs.csv`
- Paste your resume text in **My Profile**
- Review match scores and generate draft documents
- Save jobs to **Application Tracker**

## Project structure
```text
ai-agentic-job-application-agent/
├── app/
│   ├── main.py
│   ├── agents/
│   │   └── job_agent.py
│   └── services/
│       ├── ai_writer.py
│       ├── database.py
│       └── matching.py
├── assets/
├── data/sample_jobs.csv
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

## Architecture

1. **Job intake** — CSV/manual entry or a future approved API connector.
2. **Matching agent** — calculates keyword overlap and a transparent match score.
3. **Drafting agent** — creates resume suggestions and cover letters (LLM optional).
4. **Review gate** — user edits and approves all generated content.
5. **Tracker** — stores job status and follow-up dates locally in SQLite.

## Job-source integrations

Use official APIs, employer career-site feeds, or job-board integrations whose terms explicitly permit your use. Do not automate login-protected pages, evade bot protections, or collect data against site terms. The sample app intentionally uses CSV/manual intake so it works immediately without credentials.

## Privacy and security

- Resume text and application records are stored locally in `data/job_agent.db`.
- Keep API keys in `.env`; do not commit secrets.
- Avoid entering sensitive personal data into prompts unless necessary.
- Review AI output for factual accuracy. Never invent qualifications, dates, employers, or certifications.
- Delete local database files if you want to remove stored profile/application data.

## Roadmap
- Approved job-source API adapters
- Google Sheets export/sync
- Gmail draft integration (user sends)
- Browser-assisted form filling with a per-site allowlist and explicit review
- Multi-resume profiles and skill-gap analytics
- Deployment with authentication and encrypted storage

## Disclaimer
This is an educational portfolio project, not a guaranteed job-placement tool. Job listings and generated content require user verification. No application is submitted automatically.

## License
MIT — see `LICENSE`.
