import streamlit as st


def render_revise_button() -> None:
    st.markdown(
        """
        <style>
        .revise-here-btn {
            position: fixed;
            left: 18px;
            bottom: 18px;
            z-index: 9999;
            background: #0f766e;
            color: #ffffff !important;
            text-decoration: none;
            font-weight: 600;
            font-size: 14px;
            padding: 10px 14px;
            border-radius: 10px;
            box-shadow: 0 8px 18px rgba(0, 0, 0, 0.22);
        }
        .revise-here-btn:hover {
            background: #115e59;
        }
        </style>
        <a class="revise-here-btn" href="https://flashpal-ai.vercel.app/" target="_blank" rel="noopener noreferrer">
            Revise Here
        </a>
        """,
        unsafe_allow_html=True,
    )
