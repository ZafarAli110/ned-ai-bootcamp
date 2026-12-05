"""Tiny browser storage bridge for Streamlit using built-in st.components.v2.

Why this exists:
- `st.session_state` lives in Python server RAM (per browser tab / WebSocket),
  so pressing browser Refresh wipes it.
- Browser `localStorage`, `sessionStorage`, and `document.cookie` live inside
  the user's browser, so JavaScript is needed to read/write them.
- Streamlit's built-in `st.components.v2.component` runs trusted JS directly
  on the app page (no third-party pip packages required).

How to inspect each storage in Chrome / Edge DevTools:
- localStorage:   DevTools -> Application -> Storage -> Local Storage
- sessionStorage: DevTools -> Application -> Storage -> Session Storage
- Cookies:        DevTools -> Application -> Storage -> Cookies
- session_state:  Not in browser storage! Check DevTools -> Network -> WS -> _stcore/stream
                  and inspect in the UI with `st.write(dict(st.session_state))`.
"""

import json
from typing import Any, Literal
from urllib.parse import unquote

import streamlit as st

StorageKind = Literal["local", "session", "cookie"]

# ---------------------------------------------------------------------------
# 1. JS component that READS a key from localStorage, sessionStorage, or cookie
#    and sends the raw string back to Python once on page load / refresh.
# ---------------------------------------------------------------------------
_READ_JS = """
export default function(component) {
    const { data, setTriggerValue } = component;
    if (!data || !data.key) return;

    let raw = null;
    if (data.storage === "local") {
        raw = window.localStorage.getItem(data.key);
    } else if (data.storage === "session") {
        raw = window.sessionStorage.getItem(data.key);
    } else if (data.storage === "cookie") {
        const prefix = encodeURIComponent(data.key) + "=";
        const match = document.cookie
            .split("; ")
            .find((row) => row.startsWith(prefix));
        raw = match ? decodeURIComponent(match.slice(prefix.length)) : null;
    }

    // Send the value (even if null) back to Python so Python knows hydration finished.
    setTriggerValue("loaded", { raw: raw });
}
"""

# ---------------------------------------------------------------------------
# 2. JS component that WRITES (or deletes when value is None) a key in the
#    chosen browser storage. Never triggers a Python rerun.
# ---------------------------------------------------------------------------
_WRITE_JS = """
export default function(component) {
    const { data } = component;
    if (!data || !data.key) return;

    if (data.storage === "local") {
        if (data.value === null) {
            window.localStorage.removeItem(data.key);
        } else {
            window.localStorage.setItem(data.key, data.value);
        }
    } else if (data.storage === "session") {
        if (data.value === null) {
            window.sessionStorage.removeItem(data.key);
        } else {
            window.sessionStorage.setItem(data.key, data.value);
        }
    } else if (data.storage === "cookie") {
        if (data.value === null) {
            document.cookie = `${encodeURIComponent(data.key)}=; path=/; max-age=0; SameSite=Lax`;
        } else {
            // max-age=86400 keeps the cookie for 24 hours across browser refreshes.
            document.cookie = `${encodeURIComponent(data.key)}=${encodeURIComponent(data.value)}; path=/; max-age=86400; SameSite=Lax`;
        }
    }
}
"""

_reader_component = st.components.v2.component("ned_browser_storage_reader", js=_READ_JS)
_writer_component = st.components.v2.component("ned_browser_storage_writer", js=_WRITE_JS)


def hydrate_from_browser(
    state_key: str,
    storage: StorageKind,
    storage_key: str,
    default: Any,
) -> bool:
    """Load a JSON value from browser storage into `st.session_state[state_key]` once per page load.

    Call this near the TOP of your Streamlit script (before rendering widgets).
    Returns True once hydration is complete, or False on the initial read pass.
    """
    hydrated_flag = f"_hydrated_{storage}_{storage_key}"

    # Ensure the session_state key exists with a safe default on the very first pass.
    if state_key not in st.session_state:
        st.session_state[state_key] = default

    if st.session_state.get(hydrated_flag, False):
        return True

    # Cookie shortcut: browsers automatically send cookies in HTTP headers on Refresh,
    # so Python can read them directly via `st.context.cookies` without a JS roundtrip!
    if storage == "cookie":
        raw_cookie = st.context.cookies.get(storage_key)
        if isinstance(raw_cookie, str):
            try:
                st.session_state[state_key] = json.loads(unquote(raw_cookie))
            except json.JSONDecodeError:
                st.session_state[state_key] = default
        st.session_state[hydrated_flag] = True
        return True

    # For localStorage and sessionStorage, ask the browser via our JS reader component.
    result = _reader_component(
        key=f"read_{storage}_{storage_key}",
        data={"storage": storage, "key": storage_key},
        on_loaded_change=lambda: None,
    )

    if result.loaded is not None:
        raw = result.loaded.get("raw")
        if raw is not None:
            try:
                st.session_state[state_key] = json.loads(raw)
            except json.JSONDecodeError:
                st.session_state[state_key] = default
        st.session_state[hydrated_flag] = True
        st.rerun()

    return False


def save_to_browser(
    state_key: str,
    storage: StorageKind,
    storage_key: str,
) -> None:
    """Save `st.session_state[state_key]` as JSON into browser storage.

    Call this near the BOTTOM of your Streamlit script (after buttons/forms update state).
    Only writes after `hydrate_from_browser` has finished so we never overwrite saved data
    with initial defaults during page load.
    """
    hydrated_flag = f"_hydrated_{storage}_{storage_key}"
    if not st.session_state.get(hydrated_flag, False):
        return

    payload = json.dumps(st.session_state[state_key])
    _writer_component(
        key=f"write_{storage}_{storage_key}",
        data={"storage": storage, "key": storage_key, "value": payload},
    )
