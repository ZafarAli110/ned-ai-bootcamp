"""Streamlit 03: Simple Student Dashboard (sidebar, columns, metrics, and table).

No pandas required: st.dataframe() accepts a plain Python list of dicts.

Run:
    streamlit run 03_layout_and_table.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/03_layout_and_table.py  # from inside week1/day2/
"""

import streamlit as st

st.title("Student Performance Dashboard")

# Sidebar holds controls and filters
st.sidebar.header("Student Details")
name = st.sidebar.text_input("Student name", placeholder="e.g. Zafar Ali")
subject = st.sidebar.selectbox("Subject", ["Python", "SQL", "FastAPI"])
marks = st.sidebar.slider("Marks", 0, 100, 80)

# Main content area
if name.strip():
    st.header(f"Welcome, {name.strip()}!")

    # Side-by-side columns for key numbers
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Selected Marks", marks)
    with col2:
        if marks >= 50:
            st.success("Result: Pass")
        else:
            st.error("Result: Fail")

    st.subheader("Subject Scores")
    scores = [
        {"Subject": "Python", "Marks": marks if subject == "Python" else 85},
        {"Subject": "SQL", "Marks": marks if subject == "SQL" else 78},
        {"Subject": "FastAPI", "Marks": marks if subject == "FastAPI" else 90},
    ]
    st.dataframe(scores, use_container_width=True)
else:
    st.info("Enter a student name in the sidebar to view the dashboard.")
