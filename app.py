import streamlit as st
import matplotlib.pyplot as plt
from resume_parser import extract_text
from matcher import clean_text, match_resume

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="🤖",
    layout="centered"
)

# ---------------- THEME TOGGLE ----------------
if "theme" not in st.session_state:
    st.session_state.theme = "light"

def toggle_theme():
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"

st.button("🌗 Toggle Dark / Light Mode", on_click=toggle_theme)

# ---------------- THEME CSS ----------------
if st.session_state.theme == "dark":
    bg = "#0E1117"
    text = "#FAFAFA"
    card = "#1E1E1E"
else:
    bg = "#F5F7FB"
    text = "#000000"
    card = "#FFFFFF"

st.markdown(
    f"""
    <style>
    body {{ background-color: {bg}; color: {text}; }}
    .main {{ background-color: {bg}; }}
    .card {{
        background-color: {card};
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0px 4px 15px rgba(0,0,0,0.15);
        margin-bottom: 20px;
    }}
    .title {{
        text-align: center;
        font-size: 40px;
        font-weight: bold;
        color: #4CAF50;
    }}
    .subtitle {{
        text-align: center;
        font-size: 18px;
        color: gray;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- HEADER ----------------
st.markdown("<div class='title'>🤖 AI Resume Screening System</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>AI & ML powered Resume–Job Matching</div><br>", unsafe_allow_html=True)

# ---------------- SKILLS DATABASE ----------------
COMMON_SKILLS = [
    "teaching",
    "lesson planning",
    "classroom management",
    "communication",
    "student mentoring",
    "assessment",
    "computer",
    "english",
    "mathematics",
    "science"
]

def skill_match(resume, job):
    return {skill: int(skill in resume and skill in job) for skill in COMMON_SKILLS}

def resume_suggestions(skills):
    missing = [k for k, v in skills.items() if v == 0]
    suggestions = [f"Add experience or keywords related to **{m.title()}**." for m in missing]
    return suggestions, missing

def ai_explanation(score, missing):
    if score >= 80:
        return "The resume strongly matches the job description and includes most required skills."
    msg = "The score is low because important skills are missing such as "
    msg += ", ".join(missing) + ". "
    msg += "Adding these skills and aligning keywords with the job description will improve the score."
    return msg

# ---------------- JOB DESCRIPTION ----------------
st.markdown("<div class='card'><h3>📌 Job Description</h3></div>", unsafe_allow_html=True)
job_desc = st.text_area("Paste Job Description Here", height=180)

# ---------------- MULTI RESUME UPLOAD ----------------
st.markdown("<div class='card'><h3>📄 Upload Resume(s)</h3></div>", unsafe_allow_html=True)
uploaded_files = st.file_uploader(
    "Upload one or more resumes (PDF/DOCX)",
    type=["pdf", "docx"],
    accept_multiple_files=True
)

# ---------------- ANALYZE BUTTON ----------------
if st.button("🔍 Analyze Resume(s)"):

    if not uploaded_files or not job_desc:
        st.error("❌ Please upload resume(s) and paste a job description.")
    else:
        results = []

        for file in uploaded_files:
            with open(file.name, "wb") as f:
                f.write(file.getbuffer())

            resume_text = extract_text(file.name)
            resume_clean = clean_text(resume_text)
            job_clean = clean_text(job_desc)

            score = match_resume(resume_clean, job_clean)
            skills = skill_match(resume_clean, job_clean)
            suggestions, missing = resume_suggestions(skills)
            explanation = ai_explanation(score, missing)

            results.append({
                "Candidate": file.name,
                "Score": score,
                "Skills": skills,
                "Matched": sum(skills.values()),
                "Missing": len(missing),
                "Suggestions": suggestions,
                "Explanation": explanation
            })

        # ---------------- DASHBOARD ----------------
        st.markdown("<div class='card'><h3>📊 Candidate Comparison Dashboard</h3></div>", unsafe_allow_html=True)

        table = {
            "Candidate": [r["Candidate"] for r in results],
            "Score (%)": [r["Score"] for r in results],
            "Matched Skills": [r["Matched"] for r in results],
            "Missing Skills": [r["Missing"] for r in results]
        }

        st.dataframe(table)
        st.subheader("📈 Score Comparison")
        st.bar_chart({r["Candidate"]: r["Score"] for r in results})

        # ---------------- INDIVIDUAL ANALYSIS ----------------
        for r in results:
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown(f"## 👤 {r['Candidate']}")

            st.progress(r["Score"] / 100)
            st.success(f"Match Score: **{r['Score']}%**")

            # Pie Chart
            fig, ax = plt.subplots()
            ax.pie(
                [r["Matched"], r["Missing"]],
                labels=["Matched Skills", "Missing Skills"],
                autopct="%1.1f%%",
                startangle=90
            )
            ax.axis("equal")
            st.pyplot(fig)

            # Skill Bar Chart
            st.subheader("🧠 Skill-wise Match")
            st.bar_chart(r["Skills"])

            # Suggestions
            st.subheader("📄 Resume Improvement Suggestions")
            if r["Suggestions"]:
                for s in r["Suggestions"]:
                    st.write("🔹", s)
            else:
                st.success("Resume is well optimized. No improvements needed!")

            # AI Explanation
            st.subheader("🤖 AI Explanation")
            st.info(r["Explanation"])

            if r["Score"] >= 80:
                st.success("🎉 Highly Suitable Candidate")
            elif r["Score"] >= 60:
                st.info("🙂 Moderately Suitable Candidate")
            else:
                st.warning("⚠️ Low Suitability – Resume needs improvement")
