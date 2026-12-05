"""Streamlit 02: Input widgets and buttons (widgets return normal Python values).

Run:
    streamlit run 02_inputs_and_buttons.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/02_inputs_and_buttons.py  # from inside week1/day2/
"""

import streamlit as st

st.title("Streamlit Input Widgets")

# Each widget returns a regular Python value you can store in a variable.
name = st.text_input("Enter your name", placeholder="e.g. Zafar Ali")
subject = st.selectbox("Choose a subject", ["Python", "SQL", "FastAPI"])
marks = st.slider("Select marks", min_value=0, max_value=100, value=75)
show_details = st.checkbox("Show summary")

if show_details:
    st.write(f"Student: **{name or 'Guest'}** | Subject: **{subject}** | Marks: **{marks}**")

# st.button() returns True only on the click rerun.
if st.button("Check Result"):
    if marks >= 50:
        st.success(f"{name or 'Student'} passed {subject} with {marks} marks!")
    else:
        st.error(f"{name or 'Student'} needs more practice in {subject}.")
