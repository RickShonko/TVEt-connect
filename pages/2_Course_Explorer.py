import streamlit as st
from db.database import get_conn
from services.ai import explain_course_cached
from services.ui import render_revise_button

st.set_page_config(page_title="Course Explorer", page_icon="📚", layout="wide")
render_revise_button()

conn = get_conn()
courses = conn.execute("SELECT * FROM courses ORDER BY department, name").fetchall()

st.title("📚 Course Explorer")
st.caption("Understand a course: what you learn, units, and where it can lead.")

# ✅ Toggle for explanation depth
style = st.radio(
    "AI explanation style",
    ["Student-friendly", "Detailed"],
    horizontal=True
)

q = st.text_input("Search course (name/department/level)")
filtered = []
for c in courses:
    hay = f"{c['name']} {c['department']} {c['level']} {c['description']}".lower()
    if q.strip().lower() in hay:
        filtered.append(c)

if not q.strip():
    filtered = courses

for c in filtered:
    with st.expander(f"{c['name']} — {c['level']} ({c['department']})", expanded=False):
        st.write(c["description"])

        # ✅ AI explanation with caching (won’t pay twice)
        if st.button("Explain with AI", key=f"ai_{c['id']}"):
            with st.spinner("Generating explanation..."):
                try:
                    explanation = explain_course_cached(
                        course_id=int(c["id"]),
                        course_name=c["name"],
                        description=c["description"],
                        style=style
                    )
                    st.success("AI Explanation")
                    st.markdown(explanation)
                except Exception as e:
                    st.error(f"AI error: {e}")

        units = conn.execute(
            "SELECT unit_name, summary FROM course_units WHERE course_id=? ORDER BY id",
            (c["id"],)
        ).fetchall()

        if units:
            st.markdown("**Units / Topics**")
            for u in units:
                st.write(f"- **{u['unit_name']}**: {u['summary']}")
        else:
            st.info("No units added yet.")

conn.close()
