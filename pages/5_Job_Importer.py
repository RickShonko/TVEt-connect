import streamlit as st
from datetime import datetime
from db.database import get_conn
from services.job_importer import fetch_job_page, extract_job_fields_from_html
from services.ai_job_tags import extract_skills_with_weights

st.set_page_config(page_title="Job Importer", page_icon="🔗", layout="wide")

if "user" not in st.session_state:
    st.warning("Please login from Home.")
    st.stop()

if st.session_state.user["role"] != "employer":
    st.warning("This page is for employers only.")
    st.stop()

conn = get_conn()
user_id = st.session_state.user["id"]
company = conn.execute("SELECT * FROM companies WHERE user_id=?", (user_id,)).fetchone()

st.title("🔗 Job Link Importer")
st.caption("Paste a job link. We’ll try to extract details, then use AI to tag skills.")

url = st.text_input("Job URL (LinkedIn / company career page / job board)")

colA, colB = st.columns([1,1])

if "imported" not in st.session_state:
    st.session_state.imported = {"title":"", "company":"", "location":"", "description":""}

with colA:
    if st.button("Import from link", type="primary", disabled=not url.strip()):
        try:
            html = fetch_job_page(url.strip())
            data = extract_job_fields_from_html(html)
            # If company missing, default to employer company
            if not data["company"]:
                data["company"] = company["name"]
            st.session_state.imported = data
            st.success("Imported. Review/edit below.")
        except Exception as e:
            st.error("Could not import from this link (some sites block automated fetching).")
            st.info("Paste the job description manually below, then continue.")
            st.session_state.imported = {"title":"", "company":company["name"], "location":"", "description":""}

with colB:
    st.markdown("**Tip**: If LinkedIn import fails, copy the job description text and paste it into the Description box.")

st.divider()

# Editable fields
title = st.text_input("Job Title", value=st.session_state.imported["title"])
job_type = st.selectbox("Type", ["attachment", "internship", "job"])
location = st.text_input("Location", value=st.session_state.imported["location"])
deadline = st.text_input("Deadline (optional, e.g. 2026-03-20)")
description = st.text_area("Description (you can paste manually here)", value=st.session_state.imported["description"], height=220)

st.divider()

# AI skill tags
if "ai_skills" not in st.session_state:
    st.session_state.ai_skills = []

c1, c2 = st.columns([1,1])

with c1:
    if st.button("AI: Generate skill tags", type="primary", disabled=not (title.strip() and description.strip())):
        with st.spinner("Extracting skills..."):
            skills = extract_skills_with_weights(title, description)
            if not skills:
                st.error("AI skill extraction failed. Try again or shorten the description.")
            else:
                st.session_state.ai_skills = skills
                st.success(f"Generated {len(skills)} skill tags.")

with c2:
    if st.button("Clear skill tags"):
        st.session_state.ai_skills = []

# Show editable skills list
if st.session_state.ai_skills:
    st.subheader("🧠 Skill tags (edit before saving)")
    edited = []
    for i, item in enumerate(st.session_state.ai_skills):
        a, b = st.columns([3,1])
        skill = a.text_input("Skill", value=item["skill"], key=f"skill_{i}")
        weight = b.slider("Weight", 1, 5, int(item["weight"]), key=f"weight_{i}")
        if skill.strip():
            edited.append({"skill": skill.strip(), "weight": weight})
    st.session_state.ai_skills = edited

st.divider()

# Save to DB
if st.button("Save as a job post", type="primary", disabled=not title.strip()):
    now = datetime.utcnow().isoformat()

    cur = conn.execute("""
        INSERT INTO jobs(company_id, title, job_type, location, description, deadline, created_at)
        VALUES(?,?,?,?,?,?,?)
    """, (company["id"], title.strip(), job_type, location.strip(), description.strip(), deadline.strip(), now))
    job_id = cur.lastrowid

    # Ensure skills exist in skills table and attach weights
    for item in st.session_state.ai_skills:
        skill_name = item["skill"]
        weight = int(item["weight"])

        conn.execute("INSERT OR IGNORE INTO skills(name) VALUES(?)", (skill_name,))
        sid = conn.execute("SELECT id FROM skills WHERE name=?", (skill_name,)).fetchone()["id"]

        conn.execute(
            "INSERT OR REPLACE INTO job_skills(job_id, skill_id, weight) VALUES(?,?,?)",
            (job_id, sid, weight)
        )

    conn.commit()
    st.success("Saved! Students will now see it in matching.")
    st.session_state.imported = {"title":"", "company":company["name"], "location":"", "description":""}
    st.session_state.ai_skills = []
    st.rerun()

conn.close()