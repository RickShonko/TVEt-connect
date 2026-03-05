import streamlit as st
from openai import OpenAI

def get_client():
    return OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

@st.cache_data(show_spinner=False, ttl=60 * 60 * 24 * 14)  # cache for 14 days
def explain_course_cached(course_id: int, course_name: str, description: str, style: str) -> str:
    """
    Cached AI explanation per course + style.
    ttl=14 days so it refreshes sometimes, but avoids repeated costs.
    """
    client = get_client()

    if style == "Student-friendly":
        tone = "Use very simple language, short sentences, and bullet points. Explain like to a TVET student."
        length = "Keep it short (about 120-180 words)."
    else:
        tone = "Be more detailed and structured, still clear and practical."
        length = "Give more detail (about 250-400 words)."

    prompt = f"""
You are helping TVET students in Kenya understand courses and careers.

{tone}
{length}

Course: {course_name}
Description: {description}

Include these sections with headings:
1) What you learn
2) Key tools & skills you gain
3) Jobs/attachments you can do after this course (give 6-10 examples)
4) Where you can work (industries/places)
5) Progression path (how to grow from beginner to advanced)

Return in clean markdown.
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )
    return response.output_text