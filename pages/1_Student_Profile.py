import streamlit as st
from db.database import get_conn
from services.ui import render_revise_button

st.set_page_config(page_title="Student Profile", page_icon="🧑‍🎓", layout="wide")
render_revise_button()

if "user" not in st.session_state:
    st.warning("Please login from Home.")
    st.stop()

if st.session_state.user["role"] != "student":
    st.warning("This page is for students only.")
    st.stop()

conn = get_conn()
user_id = st.session_state.user["id"]

student = conn.execute("SELECT * FROM students WHERE user_id=?", (user_id,)).fetchone()
courses = conn.execute("SELECT id, name, level FROM courses ORDER BY name").fetchall()
skills = conn.execute("SELECT id, name FROM skills ORDER BY name").fetchall()

st.title("🧑‍🎓 Student Profile")

with st.form("profile_form"):
    full_name = st.text_input("Full name", value=student["full_name"])
    course_options = {f"{c['name']} ({c['level']})": c["id"] for c in courses}
    current_course_id = student["course_id"]
    current_label = None
    for label, cid in course_options.items():
        if cid == current_course_id:
            current_label = label
            break
    course_label = st.selectbox("Course", options=["(None)"] + list(course_options.keys()),
                                index=(0 if current_label is None else 1 + list(course_options.keys()).index(current_label)))
    county = st.text_input("County / Location", value=student["county"] or "")
    year_of_study = st.text_input("Year of study", value=student["year_of_study"] or "")
    bio = st.text_area("Bio", value=student["bio"] or "", height=120)

    submitted = st.form_submit_button("Save profile", type="primary")
    if submitted:
        new_course_id = None if course_label == "(None)" else course_options[course_label]
        conn.execute("""
            UPDATE students SET full_name=?, course_id=?, county=?, year_of_study=?, bio=?
            WHERE user_id=?
        """, (full_name, new_course_id, county, year_of_study, bio, user_id))
        conn.commit()
        st.success("Saved!")

st.divider()
st.subheader("✅ Your skills")

# current student skills
rows = conn.execute("""
    SELECT ss.skill_id, sk.name, ss.level
    FROM student_skills ss
    JOIN skills sk ON sk.id = ss.skill_id
    WHERE ss.student_id=?
    ORDER BY sk.name
""", (student["id"],)).fetchall()

if rows:
    for r in rows:
        col1, col2, col3 = st.columns([3,2,1])
        col1.write(f"**{r['name']}**")
        new_lvl = col2.slider("Level", 1, 5, int(r["level"]), key=f"lvl_{r['skill_id']}")
        if new_lvl != r["level"]:
            conn.execute("UPDATE student_skills SET level=? WHERE student_id=? AND skill_id=?",
                         (new_lvl, student["id"], r["skill_id"]))
            conn.commit()
        if col3.button("Remove", key=f"rm_{r['skill_id']}"):
            conn.execute("DELETE FROM student_skills WHERE student_id=? AND skill_id=?",
                         (student["id"], r["skill_id"]))
            conn.commit()
            st.rerun()
else:
    st.info("No skills yet. Add some below.")

st.divider()
st.subheader("➕ Add a skill")

skill_map = {s["name"]: s["id"] for s in skills}
skill_name = st.selectbox("Skill", options=list(skill_map.keys()))
level = st.slider("Level (1 beginner → 5 strong)", 1, 5, 3)

if st.button("Add skill", type="primary"):
    sid = skill_map[skill_name]
    try:
        conn.execute("INSERT INTO student_skills(student_id, skill_id, level) VALUES(?,?,?)",
                     (student["id"], sid, level))
        conn.commit()
        st.success("Added!")
        st.rerun()
    except Exception:
        conn.execute("UPDATE student_skills SET level=? WHERE student_id=? AND skill_id=?",
                     (level, student["id"], sid))
        conn.commit()
        st.success("Updated!")
        st.rerun()

conn.close()
