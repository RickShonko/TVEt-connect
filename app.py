import streamlit as st
from db.database import init_db
from db.seed import seed_if_empty
from services.auth import create_user, get_user_by_email, verify_password, ensure_student_profile, ensure_company_profile
from services.ui import render_revise_button
from pathlib import Path
import streamlit as st


st.set_page_config(page_title="TVET Connect", page_icon="🎓", layout="wide")
render_revise_button()

def load_css():
    css_path = Path("assets/styles.css")
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

load_css()

# init
init_db()
seed_if_empty()

def logout():
    st.session_state.clear()
    st.rerun()

def auth_gate():
    if "user" not in st.session_state:
        st.title("🎓 TVET Connect")
        st.caption("Connect TVET students to industries: course info + job matching + attachments.")

        tab1, tab2 = st.tabs(["Login", "Create account"])

        with tab1:
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_pw")
            if st.button("Login", type="primary"):
                user = get_user_by_email(email)
                if not user or not verify_password(password, user["password_hash"]):
                    st.error("Invalid email or password.")
                else:
                    st.session_state.user = dict(user)
                    st.success("Logged in!")
                    st.rerun()

        with tab2:
            role = st.selectbox("I am a...", ["student", "employer"])
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_pw")
            full_name_or_company = st.text_input("Full name (student) / Company name (employer)")
            if st.button("Create account"):
                try:
                    uid = create_user(email, password, role)
                    if role == "student":
                        ensure_student_profile(uid, full_name_or_company or "New Student")
                    else:
                        ensure_company_profile(uid, full_name_or_company or "New Company")
                    st.success("Account created. You can now login.")
                except Exception as e:
                    st.error(f"Could not create account: {e}")

        st.stop()

auth_gate()

# Top bar
st.sidebar.success(f"Logged in as: {st.session_state.user['email']}")
st.sidebar.write(f"Role: **{st.session_state.user['role']}**")
if st.sidebar.button("Logout"):
    logout()

st.title("🏠 Home")
st.write("Use the sidebar to navigate pages.")
st.info("Start with **Course Explorer**, then fill your profile/skills, then check **Jobs Matching**.")
