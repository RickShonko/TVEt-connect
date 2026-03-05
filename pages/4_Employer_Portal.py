import streamlit as st
from datetime import datetime
from db.database import get_conn
from services.ui import render_revise_button

st.set_page_config(page_title="Employer Portal", page_icon="🏭", layout="wide")
render_revise_button()

if "user" not in st.session_state:
    st.warning("Please login from Home.")
    st.stop()

if st.session_state.user["role"] != "employer":
    st.warning("This page is for employers only.")
    st.stop()

conn = get_conn()
user_id = st.session_state.user["id"]
company = conn.execute("SELECT * FROM companies WHERE user_id=?", (user_id,)).fetchone()
skills = conn.execute("SELECT id, name FROM skills ORDER BY name").fetchall()

st.title("🏭 Employer Portal")

with st.form("company_form"):
    name = st.text_input("Company name", value=company["name"])
    sector = st.text_input("Sector", value=company["sector"] or "")
    location = st.text_input("Location", value=company["location"] or "")
    submitted = st.form_submit_button("Save company", type="primary")
    if submitted:
        conn.execute("UPDATE companies SET name=?, sector=?, location=? WHERE user_id=?",
                     (name, sector, location, user_id))
        conn.commit()
        st.success("Saved!")

st.divider()
st.subheader("➕ Post an opportunity")

skill_map = {s["name"]: s["id"] for s in skills}

with st.form("job_form"):
    title = st.text_input("Title (e.g. Electrical Attachment - March Intake)")
    job_type = st.selectbox("Type", ["attachment", "internship", "job"])
    job_location = st.text_input("Location (e.g. Nairobi, Kiambu, Mombasa)")
    deadline = st.text_input("Deadline (optional, e.g. 2026-03-20)")
    description = st.text_area("Description", height=120)

    st.markdown("**Required skills (choose up to 6)**")
    chosen = []
    for i in range(6):
        c1, c2 = st.columns([3,2])
        sname = c1.selectbox(f"Skill #{i+1}", options=["(none)"] + list(skill_map.keys()), key=f"sk_{i}")
        weight = c2.slider("Weight", 1, 5, 3, key=f"w_{i}")
        if sname != "(none)":
            chosen.append((skill_map[sname], weight))

    post = st.form_submit_button("Post opportunity", type="primary")
    if post:
        if not title.strip():
            st.error("Title is required.")
        else:
            now = datetime.utcnow().isoformat()
            cur = conn.execute("""
                INSERT INTO jobs(company_id, title, job_type, location, description, deadline, created_at)
                VALUES(?,?,?,?,?,?,?)
            """, (company["id"], title, job_type, job_location, description, deadline, now))
            job_id = cur.lastrowid
            # insert skills
            for sid, w in chosen:
                conn.execute("INSERT INTO job_skills(job_id, skill_id, weight) VALUES(?,?,?)", (job_id, sid, w))
            conn.commit()
            st.success("Posted!")
            st.rerun()

st.divider()
st.subheader("📌 Your posted opportunities")

jobs = conn.execute("""
    SELECT * FROM jobs WHERE company_id=? ORDER BY created_at DESC
""", (company["id"],)).fetchall()

if not jobs:
    st.info("No opportunities yet.")
else:
    for j in jobs:
        with st.expander(f"{j['title']} ({j['job_type']})", expanded=False):
            st.write(f"**Location:** {j['location'] or '—'}")
            st.write(f"**Deadline:** {j['deadline'] or '—'}")
            st.write(j["description"] or "")
            reqs = conn.execute("""
                SELECT sk.name, js.weight
                FROM job_skills js
                JOIN skills sk ON sk.id = js.skill_id
                WHERE js.job_id=?
                ORDER BY js.weight DESC
            """, (j["id"],)).fetchall()
            if reqs:
                st.markdown("**Required skills**")
                for r in reqs:
                    st.write(f"- {r['name']} (weight {r['weight']})")

            st.markdown("**Applicants**")
            apps = conn.execute("""
                SELECT a.status, s.full_name, s.county, s.year_of_study
                FROM applications a
                JOIN students s ON s.id = a.student_id
                WHERE a.job_id=?
                ORDER BY a.created_at DESC
            """, (j["id"],)).fetchall()
            if not apps:
                st.info("No applications yet.")
            else:
                for a in apps:
                    st.write(f"- **{a['full_name']}** — {a['county'] or '—'} — {a['year_of_study'] or '—'} — *{a['status']}*")

conn.close()
