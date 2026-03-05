import streamlit as st
from db.database import get_conn
from services.matching import get_student_id_for_user, compute_matches_for_student
from services.ui import render_revise_button

st.set_page_config(page_title="Jobs Matching", page_icon="🧩", layout="wide")
render_revise_button()

if "user" not in st.session_state:
    st.warning("Please login from Home.")
    st.stop()

if st.session_state.user["role"] != "student":
    st.warning("This page is for students only.")
    st.stop()

st.title("🧩 Jobs Matching")
st.caption("Ranked opportunities based on your skills + a small location bonus.")

student_id = get_student_id_for_user(st.session_state.user["id"])
if not student_id:
    st.error("Student profile not found.")
    st.stop()

limit = st.slider("How many results?", 5, 30, 15)
matches = compute_matches_for_student(student_id, limit=limit)

if not matches:
    st.info("No jobs posted yet. Check again later.")
    st.stop()

for m in matches:
    score_pct = int(round(m["score"] * 100))
    with st.container(border=True):
        cols = st.columns([4,2,2,2])
        cols[0].markdown(f"### {m['title']}")
        cols[1].write(f"**Company:** {m['company']}")
        cols[2].write(f"**Type:** {m['job_type']}")
        cols[3].write(f"**Score:** {score_pct}%")

        st.write(f"**Location:** {m['location'] or '—'}   |   **Deadline:** {m['deadline'] or '—'}")
        if m["reasons"]:
            st.markdown("**Why this match?**")
            for r in m["reasons"]:
                st.write(f"- {r}")

        # quick apply
        conn = get_conn()
        already = conn.execute(
            "SELECT id FROM applications WHERE job_id=? AND student_id=?",
            (m["job_id"], student_id)
        ).fetchone()
        conn.close()

        if already:
            st.success("Applied ✅")
        else:
            if st.button("Apply", key=f"apply_{m['job_id']}", type="primary"):
                conn = get_conn()
                conn.execute(
                    "INSERT INTO applications(job_id, student_id, status, created_at) VALUES(?,?,?,datetime('now'))",
                    (m["job_id"], student_id, "applied")
                )
                conn.commit()
                conn.close()
                st.success("Applied!")
                st.rerun()
