"""Streamlit 05: Basic Form Example (st.form + sessionStorage persistence).

Why use `with st.form(...)`?
- Without a form, Streamlit reruns the script on EVERY keystroke or dropdown change.
- Inside `with st.form(...)`, inputs are batched and Streamlit reruns ONLY once
  when the user clicks `st.form_submit_button(...)`.

Persistence note:
- Submitted entries are mirrored into browser `sessionStorage` (key: `ned_basic_form_entries`).
- Refreshing this tab keeps your entries; closing the tab or opening a new tab clears them.
- Inspect in Chrome/Edge DevTools -> Application -> Session Storage.

Run:
    streamlit run 05_basic_form.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/05_basic_form.py  # from inside week1/day2/
"""

import streamlit as st

from browser_storage import hydrate_from_browser, save_to_browser

st.title("Basic Streamlit Form")
st.caption("Inputs inside `st.form` wait until you click Submit. Entries persist in browser sessionStorage.")

# Hydrate submitted entries from browser sessionStorage once on page load / Refresh.
hydrate_from_browser("submissions", "session", "ned_basic_form_entries", default=[])

# `clear_on_submit=True` automatically empties the inputs after a successful submit
with st.form("student_form", clear_on_submit=True):
    full_name = st.text_input("Full Name", placeholder="e.g. Zafar Ali")
    track = st.selectbox("Favorite Topic Today", ["Git", "pytest", "Streamlit", "FastAPI", "SQLite"])
    experience = st.slider("Python Comfort (1 to 10)", min_value=1, max_value=10, value=6)
    submitted = st.form_submit_button("Save Entry")

if submitted:
    if not full_name.strip():
        st.error("Please enter your full name before submitting.")
    else:
        st.session_state.submissions.append(
            {
                "Name": full_name.strip(),
                "Topic": track,
                "Comfort": experience,
            }
        )
        st.success(f"Saved entry for {full_name.strip()} (mirrored to sessionStorage)!")

st.subheader("Saved Entries (persisted in sessionStorage)")
if st.session_state.submissions:
    st.dataframe(st.session_state.submissions, use_container_width=True)
else:
    st.info("No submissions yet. Fill the form above and click Save Entry.")

st.caption("Press Refresh in this tab: your entries stay! Open a new tab or close this tab to reset.")

# Save the latest submissions list back to browser sessionStorage after every rerun.
save_to_browser("submissions", "session", "ned_basic_form_entries")
