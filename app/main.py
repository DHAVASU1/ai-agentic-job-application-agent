import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from app.agents.job_agent import JobApplicationAgent
from app.services.database import init_db, add_application, get_applications, update_status, delete_application

load_dotenv()
init_db()
agent = JobApplicationAgent()

st.set_page_config(page_title="JobAgent | AI Job Application Assistant",
                   page_icon="🚀", layout="wide")
st.markdown("""
<style>
.main {background: linear-gradient(180deg,#f8f7ff 0%,#ffffff 45%);}
.block-container {padding-top: 1.6rem;}
.hero {padding:1.5rem 1.8rem;border-radius:18px;color:white;
background:linear-gradient(110deg,#17134b,#5937c8 65%,#8a6cf0);}
.hero h1 {color:white;margin-bottom:.2rem;}
.small-muted {color:#6b7280;font-size:.9rem;}
div[data-testid="stMetric"] {background:#fff;border:1px solid #e8e4ff;padding:14px;border-radius:14px;}
</style>
<div class="hero">
<h1>🚀 JobAgent — Your AI Job Application Assistant</h1>
<p>Search smarter · Match your skills · Draft with GenAI · Track every opportunity</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🤖 JobAgent")
    page = st.radio("Navigation", ["Dashboard", "My Profile", "Job Search & Match",
                                  "Draft Documents", "Application Tracker", "About"])
    st.caption("Human approval required before any application is submitted.")

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if page == "Dashboard":
    apps = get_applications()
    df = pd.DataFrame(apps)
    total = len(apps)
    applied = sum(a["status"] == "Applied" for a in apps)
    interviews = sum(a["status"] == "Interview" for a in apps)
    saved = sum(a["status"] == "Saved" for a in apps)
    st.subheader("Your job search at a glance")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Tracked jobs", total)
    c2.metric("Applied", applied)
    c3.metric("Interviews", interviews)
    c4.metric("Saved", saved)
    st.markdown("### Recent activity")
    if apps:
        st.dataframe(df[["company","role","location","status","match_score","follow_up_date"]].head(8),
                     use_container_width=True, hide_index=True)
    else:
        st.info("No applications yet. Import the sample jobs to get started.")
    st.markdown("### Workflow")
    st.write("🔎 Find jobs  →  🎯 Match profile  →  ✍️ Draft documents  →  👀 Review  →  ✅ Apply yourself  →  📊 Track")

elif page == "My Profile":
    st.subheader("My Profile & Resume")
    st.caption("Paste resume text. It is stored in this browser session only; application records are stored in local SQLite.")
    st.session_state.resume_text = st.text_area("Resume text", value=st.session_state.resume_text,
                                                 height=320, placeholder="Paste your resume text here...")
    st.success(f"Resume text loaded: {len(st.session_state.resume_text)} characters")
    st.info("Tip: remove sensitive personal information before using an external LLM.")

elif page == "Job Search & Match":
    st.subheader("Job Search & Match")
    st.write("Import a CSV from a permitted source or add a role manually. No job-board scraping is performed.")
    uploaded = st.file_uploader("Upload jobs CSV", type=["csv"])
    if uploaded:
        jobs_df = pd.read_csv(uploaded).fillna("")
    else:
        sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_jobs.csv"
        jobs_df = pd.read_csv(sample_path).fillna("")
        st.caption("Showing bundled sample jobs. Upload your own CSV to replace them.")
    required_cols = {"company","role","description"}
    if required_cols.issubset(jobs_df.columns):
        results = []
        for _, row in jobs_df.iterrows():
            job = row.to_dict()
            score = agent.evaluate(st.session_state.resume_text, job)
            results.append({**job, **score})
        out = pd.DataFrame(results)
        if not st.session_state.resume_text:
            st.warning("Add your resume under My Profile to get meaningful match scores.")
        st.dataframe(out[["company","role","location","score","matched_keywords"]]
                     if "location" in out else out[["company","role","score","matched_keywords"]],
                     use_container_width=True, hide_index=True)
        st.markdown("### Save a job to your tracker")
        labels = [f"{r.get('company')} — {r.get('role')}" for r in results]
        choice = st.selectbox("Choose job", range(len(results)),
                              format_func=lambda i: labels[i])
        if st.button("➕ Save selected job", type="primary"):
            add_application(results[choice], results[choice]["score"])
            st.success("Saved to Application Tracker.")
    else:
        st.error("CSV must contain company, role, and description columns.")

elif page == "Draft Documents":
    st.subheader("GenAI Document Studio")
    st.caption("Generated content is a draft. Verify every statement before using it.")
    jobs = get_applications()
    if not jobs:
        st.info("Save a job from Job Search & Match first.")
    else:
        selected = st.selectbox("Select tracked role", jobs,
            format_func=lambda j: f"{j['company']} — {j['role']}")
        if not st.session_state.resume_text:
            st.warning("Add your resume in My Profile before generating documents.")
        col1,col2 = st.columns(2)
        with col1:
            if st.button("✨ Generate cover letter", disabled=not bool(st.session_state.resume_text)):
                st.session_state.cover = agent.draft_cover_letter(st.session_state.resume_text, selected)
        with col2:
            if st.button("🪄 Generate resume tailoring suggestions", disabled=not bool(st.session_state.resume_text)):
                st.session_state.tailor = agent.tailor_resume(st.session_state.resume_text, selected)
        if "cover" in st.session_state:
            st.markdown("#### Cover letter draft")
            st.text_area("Edit before use", st.session_state.cover, height=260, key="cover_edit")
            st.download_button("Download cover letter", st.session_state.cover_edit,
                               file_name="cover_letter_draft.txt")
        if "tailor" in st.session_state:
            st.markdown("#### Resume tailoring suggestions")
            st.text_area("Review suggestions", st.session_state.tailor, height=260, key="tailor_edit")
            st.download_button("Download suggestions", st.session_state.tailor_edit,
                               file_name="resume_tailoring_suggestions.txt")

elif page == "Application Tracker":
    st.subheader("Application Tracker")
    apps = get_applications()
    if apps:
        for item in apps:
            with st.expander(f"{item['company']} — {item['role']} | {item['status']}"):
                st.write(f"Location: {item['location']} · Match: {item['match_score']}%")
                if item["job_url"]:
                    st.markdown(f"[Open job posting]({item['job_url']})")
                status = st.selectbox("Update status",
                    ["Saved","Preparing","Applied","Interview","Rejected","Offer"],
                    index=["Saved","Preparing","Applied","Interview","Rejected","Offer"].index(item["status"]),
                    key=f"status_{item['id']}")
                a,b = st.columns(2)
                if a.button("Update status", key=f"update_{item['id']}"):
                    update_status(item["id"], status)
                    st.rerun()
                if b.button("Delete record", key=f"delete_{item['id']}"):
                    delete_application(item["id"])
                    st.rerun()
        export = pd.DataFrame(apps).to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export tracker CSV", export, "job_applications.csv", "text/csv")
    else:
        st.info("Your tracker is empty. Save jobs from Job Search & Match.")

elif page == "About":
    st.subheader("About this project")
    st.markdown("""
**AI Agentic Job Application Automation System** demonstrates a responsible, human-in-the-loop GenAI workflow.

- **GenAI:** optional OpenAI API for personalized drafts
- **Agent orchestration:** modular JobApplicationAgent
- **Matching:** explainable keyword coverage score
- **UI:** Streamlit
- **Storage:** SQLite
- **Data:** CSV import and manual tracking

**Safety:** no automatic final submission, credential collection, CAPTCHA bypass, or unauthorized scraping.
""")
    st.image(str(Path(__file__).resolve().parents[1] / "assets" / "workflow-architecture.png"),
             caption="High-level workflow architecture", use_container_width=True)
