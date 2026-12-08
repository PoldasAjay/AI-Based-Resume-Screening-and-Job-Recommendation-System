import streamlit as st
import pandas as pd
from database.connection import init_db, get_connection
from utils.auth import hash_password, verify_password
from modules.resume_parser import extract_text
from modules.skill_matcher import extract_skills, calculate_match

st.set_page_config(page_title="AI Resume Screening", page_icon="📄", layout="wide")
init_db()

if "user" not in st.session_state:
    st.session_state.user = None

def register():
    st.subheader("Create candidate account")
    with st.form("register_form"):
        name = st.text_input("Full name")
        email = st.text_input("Email").strip().lower()
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Register")
    if submitted:
        if not name or not email or len(password) < 6:
            st.error("Enter your name, a valid email, and a password of at least 6 characters.")
        else:
            try:
                with get_connection() as conn:
                    conn.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,'candidate')",
                                 (name, email, hash_password(password)))
                st.success("Account created. You can now log in.")
            except Exception:
                st.error("That email may already be registered.")

def login():
    st.subheader("Login")
    with st.form("login_form"):
        email = st.text_input("Email").strip().lower()
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
    if submitted:
        with get_connection() as conn:
            user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and verify_password(password, user["password_hash"]):
            st.session_state.user = dict(user)
            st.rerun()
        else:
            st.error("Incorrect email or password.")

def candidate_page(user):
    st.title(f"Welcome, {user['name']}")
    tab1, tab2, tab3 = st.tabs(["Upload resume", "Job recommendations", "My applications"])
    with tab1:
        uploaded = st.file_uploader("Upload resume (PDF, DOCX, TXT)", type=["pdf", "docx", "txt"])
        if uploaded and st.button("Analyze and save resume"):
            try:
                text = extract_text(uploaded)
                if not text.strip():
                    st.error("No readable text found. Try a text-based PDF or DOCX.")
                else:
                    skills = extract_skills(text)
                    with get_connection() as conn:
                        conn.execute("INSERT INTO resumes(user_id,filename,extracted_text,skills) VALUES(?,?,?,?)",
                                     (user["id"], uploaded.name, text, ",".join(skills)))
                    st.success("Resume saved and analyzed.")
                    st.write("**Detected skills:**", ", ".join(skills) if skills else "No known skills detected")
            except Exception as exc:
                st.error(str(exc))
    with tab2:
        with get_connection() as conn:
            resume = conn.execute("SELECT * FROM resumes WHERE user_id=? ORDER BY id DESC LIMIT 1",
                                  (user["id"],)).fetchone()
            jobs = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()
        if not resume:
            st.info("Upload a resume first to see recommendations.")
        else:
            rows = []
            for job in jobs:
                score, skills, matched = calculate_match(
                    resume["extracted_text"], job["description"], job["required_skills"]
                )
                rows.append({"Job": job["title"], "Company": job["company"], "Location": job["location"],
                             "Match %": score, "Matched skills": ", ".join(matched), "Job ID": job["id"]})
            if rows:
                df = pd.DataFrame(rows).sort_values("Match %", ascending=False)
                st.dataframe(df.drop(columns=["Job ID"]), use_container_width=True, hide_index=True)
                selected = st.selectbox("Choose a job to apply", df["Job ID"].tolist(),
                                        format_func=lambda x: f"{df.loc[df['Job ID']==x, 'Job'].iloc[0]} — {df.loc[df['Job ID']==x, 'Company'].iloc[0]}")
                score = float(df.loc[df["Job ID"] == selected, "Match %"].iloc[0])
                if st.button("Apply for selected job"):
                    try:
                        with get_connection() as conn:
                            conn.execute("INSERT INTO applications(candidate_id,job_id,match_score) VALUES(?,?,?)",
                                         (user["id"], selected, score))
                        st.success("Application submitted.")
                    except Exception:
                        st.warning("You have already applied for this job.")
    with tab3:
        with get_connection() as conn:
            apps = conn.execute("""SELECT a.id,j.title,j.company,a.match_score,a.status,a.applied_at
                                   FROM applications a JOIN jobs j ON j.id=a.job_id
                                   WHERE a.candidate_id=? ORDER BY a.id DESC""", (user["id"],)).fetchall()
        if apps:
            st.dataframe(pd.DataFrame([dict(x) for x in apps]), use_container_width=True, hide_index=True)
        else:
            st.info("You have not applied to any jobs yet.")

def recruiter_page(user):
    st.title("Recruiter dashboard")
    with st.form("job_form"):
        title = st.text_input("Job title")
        company = st.text_input("Company")
        location = st.text_input("Location")
        skills = st.text_input("Required skills (comma-separated)")
        description = st.text_area("Job description")
        submit = st.form_submit_button("Post job")
    if submit:
        if title and company and description:
            with get_connection() as conn:
                conn.execute("INSERT INTO jobs(recruiter_id,title,company,location,description,required_skills) VALUES(?,?,?,?,?,?)",
                             (user["id"], title, company, location or "Not specified", description, skills))
            st.success("Job posted.")
        else:
            st.error("Title, company and description are required.")
    st.subheader("Applicants")
    with get_connection() as conn:
        rows = conn.execute("""SELECT a.id,u.name,u.email,j.title,a.match_score,a.status,a.applied_at
                               FROM applications a JOIN users u ON u.id=a.candidate_id
                               JOIN jobs j ON j.id=a.job_id
                               WHERE j.recruiter_id=? OR j.recruiter_id IS NULL
                               ORDER BY a.match_score DESC""", (user["id"],)).fetchall()
    if rows:
        st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)
    else:
        st.info("No applications yet.")

def admin_page():
    st.title("Admin dashboard")
    with get_connection() as conn:
        users = conn.execute("SELECT id,name,email,role,created_at FROM users").fetchall()
        jobs = conn.execute("SELECT id,title,company,location FROM jobs").fetchall()
        apps = conn.execute("SELECT COUNT(*) AS n FROM applications").fetchone()["n"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Users", len(users)); c2.metric("Jobs", len(jobs)); c3.metric("Applications", apps)
    st.subheader("Users")
    if users: st.dataframe(pd.DataFrame([dict(x) for x in users]), use_container_width=True, hide_index=True)
    st.subheader("Jobs")
    if jobs: st.dataframe(pd.DataFrame([dict(x) for x in jobs]), use_container_width=True, hide_index=True)

st.sidebar.title("📄 Resume Screening")
if st.session_state.user:
    user = st.session_state.user
    st.sidebar.write(f"Signed in: **{user['name']}**")
    st.sidebar.caption(f"Role: {user['role']}")
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()
    if user["role"] == "candidate": candidate_page(user)
    elif user["role"] == "recruiter": recruiter_page(user)
    else: admin_page()
else:
    choice = st.sidebar.radio("Menu", ["Login", "Register"])
    st.title("AI-Based Resume Screening and Job Recommendation System")
    st.write("Upload a resume, identify skills, compare it with job requirements, and explore job matches.")
    if choice == "Login": login()
    else: register()
    st.info("Demo logins are available after running `python seed_data.py`.")
