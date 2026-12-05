"""Streamlit 04: Reruns, st.session_state, and Browser Storage (sessionStorage, localStorage, Cookies).

Where does `st.session_state` actually live?
- NOT in browser cookies, localStorage, or sessionStorage!
- It lives in **Python server RAM** (inside the running `streamlit run` process),
  isolated per browser tab / WebSocket connection.
- Why Refresh wipes it: refreshing the page closes that WebSocket connection and
  opens a brand-new session on the Streamlit server with a fresh empty dict.
- How to inspect it in the browser:
  1. In the UI: `st.write(dict(st.session_state))` or `st.json(dict(st.session_state))`
  2. In DevTools: Network -> WS -> `_stcore/stream` (the WebSocket tying your tab to server RAM).

Where do the 3 browser storages live (and how to inspect them in Chrome/Edge DevTools)?
- `sessionStorage` -> DevTools -> Application -> Session Storage (survives Refresh in same tab; wiped on tab close)
- `localStorage`   -> DevTools -> Application -> Local Storage   (survives Refresh, new tabs, and browser restart)
- `Cookie`         -> DevTools -> Application -> Cookies         (survives Refresh + sent to server in HTTP headers;
                                                                  readable in Python via `st.context.cookies`)

Run:
    streamlit run 04_session_state_counter.py               # from inside 02_streamlit/
    streamlit run 02_streamlit/04_session_state_counter.py  # from inside week1/day2/
"""

import streamlit as st

from browser_storage import hydrate_from_browser, save_to_browser

st.title("Reruns, st.session_state & Browser Storage")

# Hydrate persisted counts from browser storage once on initial page load / Refresh.
hydrate_from_browser("session_storage_count", "session", "ned_session_count", default=0)
hydrate_from_browser("local_storage_count", "local", "ned_local_count", default=0)
hydrate_from_browser("cookie_count", "cookie", "ned_cookie_count", default=0)

# ---------------------------------------------------------------------------
# 1. Plain Python variable: resets to 0 on EVERY button click (script reruns top-to-bottom).
# ---------------------------------------------------------------------------
st.subheader("1. Plain Python variable (resets every click)")
plain_count = 0
if st.button("Increment plain variable"):
    plain_count += 1
st.write("Plain variable count:", plain_count)

st.divider()

# ---------------------------------------------------------------------------
# 2. st.session_state: lives in Python server RAM (per browser tab / WebSocket).
#    Survives button clicks, NOT browser Refresh.
#    Inspect in DevTools -> Network -> WS -> _stcore/stream (NOT Application storage).
# ---------------------------------------------------------------------------
st.subheader("2. st.session_state (Python server RAM)")
if "saved_count" not in st.session_state:
    st.session_state.saved_count = 0

if st.button("Increment session_state count"):
    st.session_state.saved_count += 1

st.write("session_state count:", st.session_state.saved_count)
st.caption(
    "Stored in Python server RAM per WebSocket tab (not in cookies/localStorage/sessionStorage). "
    "Press Refresh in your browser to watch this reset to 0."
)

# Inspect live st.session_state right inside the browser UI:
with st.expander("Inspect live st.session_state (server RAM)"):
    st.write(dict(st.session_state))

st.divider()

# ---------------------------------------------------------------------------
# 3. Browser Storage: sessionStorage, localStorage, and Cookie
#    All three survive browser Refresh! Try clicking each, then press Refresh,
#    then open a second tab to compare how they behave.
# ---------------------------------------------------------------------------
st.subheader("3. Persisting in Browser Storage (survives Refresh)")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**sessionStorage**")
    if st.button("Increment sessionStorage"):
        st.session_state.session_storage_count += 1
    st.metric("sessionStorage", st.session_state.session_storage_count)
    st.caption("Survives Refresh in **this tab**. Wiped when you close the tab or open a new tab.")

with col2:
    st.markdown("**localStorage**")
    if st.button("Increment localStorage"):
        st.session_state.local_storage_count += 1
    st.metric("localStorage", st.session_state.local_storage_count)
    st.caption("Survives Refresh, **new tabs**, and browser restart (same origin).")

with col3:
    st.markdown("**Cookie**")
    if st.button("Increment Cookie"):
        st.session_state.cookie_count += 1
    st.metric("Cookie", st.session_state.cookie_count)
    st.caption("Survives Refresh (24h) and is **sent to the server** (`st.context.cookies`).")

if st.button("Reset all browser storage counters"):
    st.session_state.session_storage_count = 0
    st.session_state.local_storage_count = 0
    st.session_state.cookie_count = 0
    # st.rerun() stops the current execution right here and immediately restarts this
    # Python script from line 1, so the metrics above redraw with 0 right away.
    st.rerun()

with st.expander("How to inspect browser storage in DevTools"):
    st.markdown(
        "- **sessionStorage:** DevTools -> `Application` -> `Session Storage` -> key `ned_session_count`\n"
        "- **localStorage:** DevTools -> `Application` -> `Local Storage` -> key `ned_local_count`\n"
        "- **Cookie:** DevTools -> `Application` -> `Cookies` -> key `ned_cookie_count`\n"
        "- **Cookies received by Python (`st.context.cookies`):**"
    )
    st.write(dict(st.context.cookies))

# Persist current counts back to browser storage at the end of every rerun.
save_to_browser("session_storage_count", "session", "ned_session_count")
save_to_browser("local_storage_count", "local", "ned_local_count")
save_to_browser("cookie_count", "cookie", "ned_cookie_count")
