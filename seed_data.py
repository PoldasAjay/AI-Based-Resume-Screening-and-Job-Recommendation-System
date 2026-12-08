from database.connection import init_db, get_connection
from utils.auth import hash_password

def main():
    init_db()
    with get_connection() as conn:
        demo_users = [
            ("Admin User", "admin@demo.local", "Admin@123", "admin"),
            ("Demo Recruiter", "recruiter@demo.local", "Recruiter@123", "recruiter"),
            ("Demo Candidate", "candidate@demo.local", "Candidate@123", "candidate"),
        ]
        for name, email, password, role in demo_users:
            exists = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
            if not exists:
                conn.execute(
                    "INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
                    (name, email, hash_password(password), role)
                )
        jobs = [
            ("Python Developer", "TechNova", "Hyderabad", "Build Python applications, APIs and automation tools.", "python,sql,flask,git"),
            ("Data Analyst", "DataBridge", "Remote", "Analyze business data and create reports and dashboards.", "python,sql,pandas,excel,power bi"),
            ("Junior ML Engineer", "AIMinds", "Bengaluru", "Develop machine learning models and evaluate their performance.", "python,machine learning,scikit-learn,numpy,pandas"),
            ("Frontend Developer", "WebWorks", "Hyderabad", "Create responsive web interfaces and work with APIs.", "html,css,javascript,react,git"),
        ]
        for title, company, location, description, skills in jobs:
            exists = conn.execute("SELECT id FROM jobs WHERE title=? AND company=?", (title, company)).fetchone()
            if not exists:
                conn.execute(
                    "INSERT INTO jobs(title,company,location,description,required_skills) VALUES(?,?,?,?,?)",
                    (title, company, location, description, skills)
                )
    print("Demo data loaded successfully.")

if __name__ == "__main__":
    main()
