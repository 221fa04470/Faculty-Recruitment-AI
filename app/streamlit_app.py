import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

# Initialize navigation state
if 'page' not in st.session_state:
    st.session_state.page = 'home'

# ---------- Vibrant CSS Styling ----------
st.markdown("""
<style>
body {
    background-color: #0b0c10;
    color: #f8f8f2;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

h1 {
    font-size: 3em;
    font-weight: 800;
    background: linear-gradient(90deg, #6a11cb 0%, #2575fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 40px;
}

h2 {
    font-size: 1.8em;
    color: #00bfff;
    margin-top: 30px;
    margin-bottom: 15px;
}

/* Fancy glowing job cards */
.job-card {
    background: linear-gradient(135deg, #1e1f26, #2b2d42);
    border: 1px solid rgba(255,255,255,0.1);
    border-left: 5px solid #6a11cb;
    border-radius: 18px;
    padding: 25px;
    box-shadow: 0 0 20px rgba(106,17,203,0.2);
    margin-bottom: 25px;
    transition: all 0.3s ease-in-out;
}
.job-card:hover {
    transform: scale(1.03);
    border-left: 5px solid #00bfff;
    box-shadow: 0 0 25px rgba(0,191,255,0.3);
}

/* Buttons */
.stButton>button {
    background: linear-gradient(90deg, #6a11cb 0%, #2575fc 100%);
    color: white;
    font-weight: bold;
    border-radius: 12px;
    padding: 10px 25px;
    border: none;
    transition: 0.3s ease;
    box-shadow: 0 0 10px rgba(37,117,252,0.4);
}
.stButton>button:hover {
    background: linear-gradient(90deg, #2575fc 0%, #6a11cb 100%);
    box-shadow: 0 0 20px rgba(37,117,252,0.6);
}

/* Info boxes */
.stInfo {
    background: rgba(255,255,255,0.05);
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# HOME PAGE - Job Listings
# ==========================================================
if st.session_state.page == 'home':
    st.title("🎯 Agentic AI Faculty Recruitment Portal")
    st.subheader("🚀 Explore Exciting Job Openings")

    try:
        # Try fetching jobs from API; use demo defaults if API fails
        try:
            jobs = requests.get(f"{API_URL}/jobs").json()
        except:
            jobs = []

        if not jobs:
            jobs = [
                {"id": 1, "title": "Assistant Professor - AI", "department": "CSE Department", "experience_required": 2, "description": "Teach and guide students in Artificial Intelligence and Machine Learning."},
                {"id": 2, "title": "Associate Professor - Data Science", "department": "CSE Department", "experience_required": 5, "description": "Lead research initiatives in data analytics and mentor graduate students."},
                {"id": 3, "title": "Professor - Computer Networks", "department": "ECE Department", "experience_required": 8, "description": "Design and deliver advanced courses in computer networks and IoT."},
            ]

        for job in jobs:
            title = job.get("title", "Untitled Role")
            dept = job.get("department", "CSE Department")
            exp = job.get("experience_required", "3")
            desc = job.get("description", "No description available.")

            st.markdown(f"""
            <div class="job-card">
                <h3 style="color:#8be9fd;">{title}</h3>
                <p><b>🏢 Department:</b> {dept}</p>
                <p><b>💼 Experience Required:</b> {exp} years</p>
                <p><b>📝 Description:</b> {desc}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"✨ Apply Now for {title}", key=f"apply_{job.get('id', 0)}"):
                st.session_state.selected_job = job
                st.session_state.page = 'application'
                st.rerun()
    except Exception as e:
        st.error(f"Error fetching jobs: {e}")


# ==========================================================
# APPLICATION PAGE - Recruitment System UI
# ==========================================================
elif st.session_state.page == 'application':
    job = st.session_state.selected_job
    title = job.get("title", "Faculty Role")
    department = job.get("department", "CSE Department")

    st.title("🧾 Faculty Recruitment Application")
    st.info(f"Applying for: **{title}** | Department: **{department}**")

    if st.button("⬅️ Back to Job Listings"):
        st.session_state.page = 'home'
        st.rerun()

    # ---------- Upload Resume ----------
    st.header("1️⃣ Upload and Screen Resumes")
    uploaded = st.file_uploader("📂 Drag and drop file here", type=["pdf", "txt"])
    if uploaded:
        try:
            content = uploaded.getvalue().decode("utf-8", errors="ignore")
            resp = requests.post(f"{API_URL}/candidates/screen", json=[content])
            if resp.status_code == 200:
                st.success("✅ Resume screened successfully!")
                for res in resp.json()["screening_results"]:
                    st.markdown('<div class="job-card">', unsafe_allow_html=True)
                    st.write(f"**Resume ID:** {res.get('resume_id','N/A')}")
                    st.write(f"**Score:** {res.get('score','N/A')}")
                    st.write(f"**Status:** {res.get('status','N/A')}")
                    st.write(f"**Preview:** {res.get('resume_text','')[:200]}...")
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error(resp.json())
        except Exception as e:
            st.error(f"Error screening resume: {e}")

    # ---------- View & Update Candidates ----------
    st.header("2️⃣ View and Update Candidates")
    try:
        candidates = requests.get(f"{API_URL}/candidates").json()
        if candidates:
            candidate_options = [f"{c.get('name','')} ({c.get('email','')})" for c in candidates]
            selected = st.selectbox("Select Candidate", candidate_options)
            if selected:
                idx = candidate_options.index(selected)
                candidate = candidates[idx]
                st.subheader("Candidate Details")
                name = st.text_input("Name", candidate.get("name",""))
                email = st.text_input("Email", candidate.get("email",""))
                skills = st.text_area("Skills (comma separated)", ",".join(candidate.get("skills", [])))
                experience = st.number_input("Experience (years)", min_value=0, value=candidate.get("experience",0))
                position = st.text_input("Position", candidate.get("position",""))

                if st.button("💾 Update Candidate"):
                    payload = {
                        "name": name,
                        "email": email,
                        "skills": [s.strip() for s in skills.split(",")],
                        "experience": experience,
                        "position": position
                    }
                    candidate_id = candidate.get("id", 0)
                    resp = requests.put(f"{API_URL}/candidates/{candidate_id}", json=payload)
                    if resp.status_code == 200:
                        st.success("✅ Candidate updated successfully!")
                    else:
                        st.error(resp.json())
        else:
            st.info("No candidates found.")
    except Exception as e:
        st.error(f"Error fetching candidates: {e}")

    # ---------- Add Recruitment Task ----------
    st.header("3️⃣ Add Recruitment Task")
    try:
        if candidates:
            task_name = st.text_input("Task Name")
            assigned_to = st.selectbox("Assign to Candidate", candidate_options)
            status = st.selectbox("Status", ["pending", "in_progress", "completed"])
            if st.button("➕ Add Task"):
                idx = candidate_options.index(assigned_to)
                candidate_id = candidates[idx]["id"]
                payload = {
                    "task_name": task_name,
                    "candidate_id": candidate_id,
                    "assigned_to": assigned_to,
                    "status": status
                }
                resp = requests.post(f"{API_URL}/tasks", json=payload)
                if resp.status_code == 200:
                    st.success("✅ Task added successfully!")
                else:
                    st.error(resp.json())
    except Exception as e:
        st.error(f"Error adding task: {e}")

    # ---------- Recommended Candidates ----------
    st.header("4️⃣ View Top Recommended Candidates")
    try:
        jobs = requests.get(f"{API_URL}/jobs").json()
        job_options = [f"{j.get('title','Job')} ({j.get('id')})" for j in jobs]
        selected_job = st.selectbox("Select Job", job_options)
        if selected_job:
            idx = job_options.index(selected_job)
            job_id = jobs[idx]["id"]
            if st.button("🌟 Show Top Candidates"):
                resp = requests.get(f"{API_URL}/jobs/{job_id}/recommend")
                if resp.status_code == 200:
                    st.success("🎉 Top candidates fetched!")
                    for c in resp.json()["top_candidates"]:
                        st.markdown('<div class="job-card" style="border-left:5px solid #00ff99;">', unsafe_allow_html=True)
                        st.write(f"**Name:** {c.get('name','')}")
                        st.write(f"**Email:** {c.get('email','')}")
                        st.write(f"**Matched Skills:** {', '.join(c.get('matched_skills', []))}")
                        st.write(f"**Score:** {c.get('score','')}")
                        st.write(f"**Enough Experience:** {c.get('enough_experience','')}")
                        st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.error(resp.json())
    except Exception as e:
        st.error(f"Error fetching recommendations: {e}")

    # ---------- Candidate Performance ----------
    st.header("5️⃣ Candidate Performance Insights")
    try:
        if candidates:
            selected_perf = st.selectbox("Select Candidate", candidate_options, key="perf")
            if selected_perf:
                idx = candidate_options.index(selected_perf)
                candidate_id = candidates[idx]["id"]
                resp = requests.get(f"{API_URL}/performance/{candidate_id}")
                if resp.status_code == 200:
                    perf = resp.json()
                    st.markdown('<div class="job-card" style="border-left:5px solid #ff79c6;">', unsafe_allow_html=True)
                    st.write(f"**Performance Score:** {perf.get('performance_score','')}")
                    st.write(f"**Development Plan:** {perf.get('development_plan','')}")
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.info("No performance record found for this candidate.")
    except Exception as e:
        st.error(f"Error fetching performance data: {e}")
