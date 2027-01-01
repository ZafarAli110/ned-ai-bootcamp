"""Purpose: Interactive workbench for tokens, next-token odds, sampling, stopping, and chat templates.

Run from the repository root:
    streamlit run week5/day1/01_llm_inference/app.py
"""

import html
import math
import random
import sys
import time
from pathlib import Path

import httpx
import streamlit as st

# Python only searches the current script's folder and installed packages for imports.
# Our shared model_settings.py file lives two folders up in week5/.
# __file__ is this script's path; .resolve() makes it absolute;
# .parents[0] is this chapter folder, .parents[1] is day1/, and .parents[2] is week5/.
WEEK5_DIR = Path(__file__).resolve().parents[2]
# sys.path is the list of folders Python checks when you write "import ...".
# Add week5/ once (avoiding duplicates on Streamlit reruns) so "from model_settings" works.
if str(WEEK5_DIR) not in sys.path:
    sys.path.insert(0, str(WEEK5_DIR))

from model_settings import (  # noqa: E402
    LLAMA_CPP_URL,
    LOCAL_SERVER_URL,
    LOCAL_START_COMMAND,
    get_connection,
    local_server_ready,
)

PROVIDERS = [
    "Local Qwen (127.0.0.1:8080)",
    "Gemini API",
    "Offline Snapshot (no server)",
]

TOKEN_PRESETS = {
    "Cat mat": "The cat sat on the mat.",
    "unbelievable": "unbelievable",
    "ChatGPT!": "ChatGPT!",
    "Jacob": "Jacob",
    "Zafar": "Zafar",
    "Urdu": "یہ ایک جملہ ہے",
    "Python": "def greet():",
}

# Saved BPE subword pieces used only when Local Qwen is not running.
SAVED_TOKENS = {
    "The cat sat on the mat.": [("The", 510), (" cat", 6525), (" sat", 3876), (" on", 327), (" the", 253), (" mat", 3082), (".", 15)],
    "unbelievable": [("un", 328), ("belie", 21002), ("vable", 17254)],
    "ChatGPT!": [("Chat", 33731), ("G", 40), ("PT", 5736), ("!", 2)],
    "Jacob": [("Jacob", 15548)],
    "Zafar": [("Z", 59), ("af", 1072), ("ar", 277)],
    "یہ ایک جملہ ہے": [("ی", 24511), ("ہ", 1420), (" ایک", 3102), (" جملہ", 41890), (" ہے", 8812)],
    "def greet():": [("def", 1545), (" greet", 16524), ("():", 14850)],
}

ASK_PRESETS = {
    "Describe a cat (3 sentences)": "Describe a cat in three sentences.",
    "Random number 1 to 10": "Pick a random number between 1 and 10. Reply with the number only.",
    "What is a token?": "In one sentence: what is a token in a language model?",
}

ODDS_PRESETS = {
    "Random number 1 to 10": "Pick a random number between 1 and 10. Reply with the number only.",
    "Capital of France": "Complete with one word: The capital of France is",
}

ILLUSTRATIVE_ODDS = {
    ODDS_PRESETS["Random number 1 to 10"]: [
        ("7", 0.60), ("3", 0.25), ("4", 0.10), ("5", 0.03), ("8", 0.02),
    ],
    ODDS_PRESETS["Capital of France"]: [
        ("Paris", 0.86), ("The", 0.10), ("a", 0.02), ("known", 0.01), ("located", 0.01),
    ],
}

OFFLINE_REPLIES = {
    "Describe a cat in three sentences.": (
        "Cats love warm sunny spots by the window. "
        "They nap for many hours during the day. "
        "They often purr softly when they feel safe."
    ),
    "Pick a random number between 1 and 10. Reply with the number only.": "7",
    "In one sentence: what is a token in a language model?": (
        "A token is a piece of text mapped to a numeric ID that a language model processes."
    ),
}


def sidebar_provider():
    """Render provider selector and local Qwen health status in the sidebar."""
    st.sidebar.header("Model Provider")
    choice = st.sidebar.radio("Choose backend", PROVIDERS, index=0)
    ready = local_server_ready()
    if ready:
        st.sidebar.success("Local Qwen server is online at 127.0.0.1:8080")
    else:
        st.sidebar.warning("Local Qwen is offline. Start llama-server or switch provider.")
        with st.sidebar.expander("How to start Local Qwen"):
            st.markdown(
                f"1. Install `llama.cpp`: `brew install llama.cpp` (macOS), "
                f"`winget install ggml.llamacpp` (Windows), or [Download llama.cpp]({LLAMA_CPP_URL}).\n"
                "2. Run this in **Terminal 1** and leave it open:"
            )
            st.code(LOCAL_START_COMMAND, language="bash")
    if choice == PROVIDERS[1]:
        try:
            get_connection("gemini")
            st.sidebar.success("GEMINI_API_KEY detected.")
        except ValueError as error:
            st.sidebar.info(str(error))
    st.sidebar.caption("Local Qwen supports live /tokenize, logprobs, and /apply-template.")
    return choice


def make_client(choice):
    """Build an OpenAI-compatible client for Local Qwen or Gemini API."""
    from openai import OpenAI

    provider = "local" if choice == PROVIDERS[0] else "gemini"
    settings = get_connection(provider)
    client = OpenAI(
        base_url=settings["MODEL_URL"],
        api_key=settings["MODEL_KEY"],
        timeout=45,
        max_retries=0,
    )
    return client, settings["MODEL_NAME"]


def render_token_boxes(pieces):
    """Render colored token boxes with token IDs underneath."""
    chips = []
    for index, (piece, token_id) in enumerate(pieces):
        safe_piece = html.escape(piece.replace(" ", "␣").replace("\n", "↵"))
        border = "#2a9d8f" if index % 2 == 0 else "#e76f51"
        bg = "rgba(42, 157, 143, 0.16)" if index % 2 == 0 else "rgba(231, 111, 81, 0.16)"
        chips.append(
            f'<span style="display:inline-block;padding:6px 10px;margin:4px;'
            f'border-radius:8px;border:1px solid {border};background:{bg};'
            f'font-family:monospace;font-size:16px;white-space:pre;">'
            f'{safe_piece}<br><small style="opacity:0.75;font-size:11px;">{token_id}</small></span>'
        )
    st.markdown("".join(chips), unsafe_allow_html=True)


def fetch_tokens(text, choice):
    """Tokenize via live llama-server /tokenize, or return clearly labeled saved splits."""
    if choice == PROVIDERS[0] and local_server_ready():
        response = httpx.post(
            f"{LOCAL_SERVER_URL}/tokenize",
            json={"content": text, "with_pieces": True},
            timeout=5.0,
        )
        response.raise_for_status()
        raw_tokens = response.json().get("tokens", [])
        pieces = []
        for item in raw_tokens:
            piece = item.get("piece", "")
            if not isinstance(piece, str):
                piece = f"<{len(piece)} bytes>"
            pieces.append((piece, item.get("id", "?")))
        return pieces, "Live Qwen tokenizer (/tokenize)"

    if text in SAVED_TOKENS:
        return SAVED_TOKENS[text], "Saved BPE snapshot (start Local Qwen for live /tokenize)"

    approx = [(word if i == 0 else " " + word, "sim") for i, word in enumerate(text.split())]
    return approx, "Offline word fallback (start Local Qwen for real Qwen token IDs)"


def filter_and_scale(candidates, top_k, top_p, temperature):
    """Apply top-k, top-p, and temperature rescaling to (token, probability) pairs."""
    sorted_items = sorted(candidates, key=lambda item: item[1], reverse=True)
    kept = []
    cumulative = 0.0
    for rank, (token, prob) in enumerate(sorted_items):
        in_k = rank < top_k
        in_p = rank == 0 or cumulative < top_p
        alive = in_k and in_p
        kept.append({"token": token, "raw": prob, "alive": alive})
        if alive:
            cumulative += prob

    if temperature == 0:
        # Greedy selection always puts 100% weight on the top surviving candidate.
        for rank, item in enumerate(kept):
            item["scaled"] = 1.0 if rank == 0 else 0.0
        return kept

    weights = [item["raw"] ** (1.0 / temperature) if item["alive"] else 0.0 for item in kept]
    total = sum(weights) or 1.0
    for item, weight in zip(kept, weights):
        item["scaled"] = weight / total
    return kept


def tab_tokens(choice):
    """Tab 1: Inspect subword pieces and token IDs."""
    st.subheader("How the model slices text into tokens")
    st.write("A language model never sees words directly. It reads subword pieces mapped to integer IDs.")
    cols = st.columns(len(TOKEN_PRESETS))
    for col, (label, sample) in zip(cols, TOKEN_PRESETS.items()):
        if col.button(label, use_container_width=True):
            st.session_state["token_text"] = sample

    text = st.text_area("Type any text to tokenize", key="token_text", value=st.session_state.get("token_text", "The cat sat on the mat."))
    try:
        pieces, source = fetch_tokens(text, choice)
    except Exception as error:
        st.error(f"Could not tokenize live text: {error}")
        return

    st.caption(f"Source: **{source}** · `␣` marks a leading space.")
    render_token_boxes(pieces)
    chars = len(text)
    ratio = round(chars / len(pieces), 1) if pieces else 0.0
    m1, m2, m3 = st.columns(3)
    m1.metric("Tokens", len(pieces))
    m2.metric("Characters", chars)
    m3.metric("Chars per token", ratio)


def tab_ask(choice):
    """Tab 2: Run one completion and inspect finish_reason, latency, and context usage."""
    st.subheader("Ask one question and watch stopping rules")
    preset_label = st.selectbox("Example prompt", list(ASK_PRESETS.keys()))
    system_msg = st.text_input("System instruction", value="You are a helpful assistant.")
    prompt = st.text_area("User prompt", value=ASK_PRESETS[preset_label], height=80)
    c1, c2 = st.columns(2)
    max_tokens = c1.slider("max_tokens (output limit)", min_value=1, max_value=200, value=60)
    stop_text = c2.text_input("Optional stop text (example: .)", value="")
    window_limit = st.number_input("Teaching context window (tokens)", min_value=64, max_value=32768, value=128)

    if st.button("Ask the model", type="primary"):
        messages = [{"role": "system", "content": system_msg}, {"role": "user", "content": prompt}]
        if choice == PROVIDERS[2]:
            base_text = OFFLINE_REPLIES.get(prompt, "Offline snapshot reply for demonstration.")
            words = base_text.split()
            reply_text = " ".join(words[:max_tokens])
            reason = "length" if len(words) > max_tokens else "stop"
            if stop_text and stop_text in reply_text:
                reply_text = reply_text.split(stop_text)[0]
                reason = "stop"
            prompt_tok = max(1, (len(system_msg) + len(prompt)) // 4)
            comp_tok = min(len(words), max_tokens)
            elapsed = 0.0
            st.caption("Source: **Offline Snapshot** (no live model call)")
        else:
            try:
                client, model = make_client(choice)
                kwargs = {"model": model, "messages": messages, "temperature": 0, "max_tokens": max_tokens}
                if stop_text:
                    kwargs["stop"] = [stop_text]
                start = time.perf_counter()
                with st.spinner("Waiting for model reply..."):
                    reply = client.chat.completions.create(**kwargs)
                elapsed = time.perf_counter() - start
                first = reply.choices[0]
                reply_text = first.message.content or ""
                reason = first.finish_reason or "unknown"
                prompt_tok = reply.usage.prompt_tokens if reply.usage else 0
                comp_tok = reply.usage.completion_tokens if reply.usage else 0
                st.caption(f"Source: **Live {model}**")
            except Exception as error:
                st.error(f"Request failed: {error}")
                return

        st.text_area("Model reply", value=reply_text, height=110, disabled=True)
        if reason == "length":
            st.warning('finish_reason = "length" (reply hit max_tokens and was cut off!)')
        else:
            st.success(f'finish_reason = "{reason}"')

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Latency", f"{elapsed:.2f}s")
        m2.metric("Prompt tokens", prompt_tok)
        m3.metric("Output tokens", comp_tok)
        m4.metric("Total used", prompt_tok + comp_tok)
        st.progress(min(1.0, (prompt_tok + comp_tok) / float(window_limit)), text=f"Context window: {prompt_tok + comp_tok} / {int(window_limit)} tokens")


def format_pct(value):
    """Format probabilities clearly so tiny or near-certain odds stay honest."""
    if value == 0:
        return "0%"
    if value < 0.001:
        return "<0.1%"
    if value < 0.01 or (0.99 < value < 1):
        return f"{value * 100:.1f}%"
    return f"{value * 100:.0f}%"


def explain_settings(raw_pairs, top_k, top_p, temperature):
    """Return plain-English explanations matching tiny-harness playground.html."""
    total_candidates = len(raw_pairs)
    if top_k >= total_candidates:
        k_text = f"k = {top_k}: all {total_candidates} candidates shown may be picked."
    elif top_k == 1:
        k_text = "k = 1: only the single most likely token may be picked."
    else:
        k_text = f"k = {top_k}: only the {top_k} most likely tokens may be picked."

    if top_p >= 1:
        p_text = "p = 1: no cut; every candidate counts."
    else:
        total = 0.0
        taken = []
        for token, prob in sorted(raw_pairs, key=lambda item: item[1], reverse=True):
            if total >= top_p and taken:
                break
            taken.append(token)
            total += prob
        joined = " + ".join(repr(tok) for tok in taken)
        p_text = (
            f"p = {top_p:.2f}: draw only among favourites adding up to {round(top_p * 100)}%"
            f" ({joined} = {round(total * 100)}%)."
        )

    if temperature == 0:
        t_text = "0: always the favourite. The same answer every time."
    elif temperature < 0.8:
        t_text = f"{temperature:.1f}: the favourite wins even more often than the model's odds say."
    elif temperature <= 1.1:
        t_text = f"{temperature:.1f}: the odds as the model gave them."
    elif temperature <= 1.5:
        t_text = f"{temperature:.1f}: underdogs win more often. More variety."
    else:
        t_text = f"{temperature:.1f}: close to random. Text starts turning to nonsense (2 is the usual max)."
    return k_text, p_text, t_text


def fetch_raw_odds(prompt, choice, system_msg="You are a helpful assistant."):
    """Fetch un-distorted first-token probabilities from Local Qwen, or return illustrative odds."""
    if choice == PROVIDERS[0] and local_server_ready():
        client, model = make_client(choice)
        # llama-server reports logprobs AFTER applying sampling settings, so ask with
        # neutral settings (temperature=1, top_p=1, top_k=0, min_p=0) to see true odds.
        reply = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt},
            ],
            temperature=1,
            top_p=1,
            max_tokens=4,
            logprobs=True,
            top_logprobs=10,
            extra_body={"top_k": 0, "min_p": 0},
        )
        content = reply.choices[0].logprobs.content or []
        if content:
            first_real = next((tok for tok in content if tok.token.strip()), content[0])
            raw = [(item.token, math.exp(item.logprob)) for item in first_real.top_logprobs]
            total = sum(prob for _, prob in raw) or 1.0
            pairs = [(token, prob / total) for token, prob in raw]
            return pairs, f"Live {model} first-token logprobs (neutral sampling)"

    return ILLUSTRATIVE_ODDS[prompt], "Illustrative odds (start Local Qwen for real logprobs)"


def tab_odds(choice):
    """Tab 3: Inspect top-k, top-p, temperature, and 10 repeated draws (matches tiny-harness)."""
    st.subheader("Next-token odds and sampling controls")
    odds_sys = st.text_input("System instruction", value="You are a helpful assistant.", key="odds_sys")
    label = st.selectbox("Odds prompt", list(ODDS_PRESETS.keys()))
    prompt = ODDS_PRESETS[label]

    if st.button("Show the odds"):
        try:
            with st.spinner("Loading first-token logprobs..."):
                pairs, source = fetch_raw_odds(prompt, choice, odds_sys)
            st.session_state["odds_data"] = (prompt, odds_sys, pairs, source)
        except Exception as error:
            st.error(f"Could not fetch live odds: {error}")

    saved = st.session_state.get("odds_data")
    if not saved or saved[0] != prompt or saved[1] != odds_sys:
        raw_pairs, source = ILLUSTRATIVE_ODDS[prompt], "Illustrative odds (click 'Show the odds' for live Local Qwen logprobs)"
    else:
        _, _, raw_pairs, source = saved

    st.caption(f"Source: **{source}**")
    c1, c2, c3 = st.columns(3)
    top_k = c1.slider("top_k (how many candidates)", 1, len(raw_pairs), len(raw_pairs))
    top_p = c2.slider("top_p (how much of the odds)", 0.05, 1.0, 1.0, step=0.05)
    temperature = c3.slider("temperature (how adventurous)", 0.0, 2.0, 1.0, step=0.1)

    k_text, p_text, t_text = explain_settings(raw_pairs, top_k, top_p, temperature)
    c1.caption(k_text)
    c2.caption(p_text)
    c3.caption(t_text)

    rows = filter_and_scale(raw_pairs, top_k, top_p, temperature)
    pickable = [repr(row["token"]) for row in rows if row["scaled"] > 0]
    st.markdown(f"**Can be picked:** {', '.join(pickable)} ({len(pickable)} of {len(rows)})")

    running = 0.0
    shown = rows[:6]
    for row in shown:
        running += row["raw"]
        status = "kept" if row["alive"] else "filtered out"
        col_a, col_b, col_c = st.columns([1.2, 3.8, 1.6])
        col_a.code(repr(row["token"]))
        col_b.progress(min(1.0, row["scaled"]))
        col_b.caption(f"model gave {format_pct(row['raw'])} · running total {format_pct(running)}")
        col_c.write(f"**{format_pct(row['scaled'])}** ({status})")

    if len(rows) > 6:
        rest_final = sum(row["scaled"] for row in rows[6:])
        rest_was = sum(row["raw"] for row in rows[6:])
        running += rest_was
        col_a, col_b, col_c = st.columns([1.2, 3.8, 1.6])
        col_a.code("other")
        col_b.progress(min(1.0, rest_final))
        col_b.caption(f"model gave {format_pct(rest_was)} · running total {format_pct(running)}")
        col_c.write(f"**{format_pct(rest_final)}** ({'kept' if rest_final > 0 else 'filtered out'})")

    st.caption("Applied in this order: top-k and top-p cross candidates out, then temperature reshapes the odds of those left.")
    st.info("Temperature controls consistency, not truth. At 0, a wrong favorite is wrong every time.")

    if st.button("Ask 10 times with these settings", type="primary"):
        counts = {}
        if choice == PROVIDERS[2]:
            rng = random.Random(42)
            tokens = [r["token"] for r in rows]
            weights = [r["scaled"] for r in rows]
            for _ in range(10):
                pick = rng.choices(tokens, weights=weights, k=1)[0]
                counts[pick] = counts.get(pick, 0) + 1
            st.caption("10 simulated draws from the displayed distribution.")
        else:
            try:
                client, model = make_client(choice)
                progress = st.progress(0.0, text="Starting 10 calls...")
                tally_slot = st.empty()
                for step in range(1, 11):
                    # openai's Python SDK rejects top_k/min_p as direct kwargs; send via extra_body.
                    kwargs = {
                        "model": model,
                        "messages": [
                            {"role": "system", "content": odds_sys},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": temperature,
                        "top_p": top_p,
                        "max_tokens": 3,
                    }
                    if choice == PROVIDERS[0]:
                        kwargs["extra_body"] = {"top_k": top_k, "min_p": 0}
                    with st.spinner(f"Running call {step}/10..."):
                        reply = client.chat.completions.create(**kwargs)
                    pick = (reply.choices[0].message.content or "").strip() or "<empty>"
                    counts[pick] = counts.get(pick, 0) + 1
                    progress.progress(step / 10.0, text=f"Completed call {step}/10")
                    live_tally = sorted(counts.items(), key=lambda item: -item[1])
                    tally_slot.write("  |  ".join(f"**{tok}** x{n}" for tok, n in live_tally))
                progress.empty()
                st.caption(f"10 live calls to **{model}**.")
                return
            except Exception as error:
                st.error(f"10-try run failed: {error}")
                return

        tally = sorted(counts.items(), key=lambda item: -item[1])
        st.write("  |  ".join(f"**{tok}** x{n}" for tok, n in tally))


def tab_template(choice):
    """Tab 4: Reveal the single flat text string produced by the chat template."""
    st.subheader("What the model actually reads")
    st.write("Before prefill, the server merges your system and user messages into one flat string with special role markers.")
    sys_msg = st.text_input("System role", value="You are a helpful assistant.", key="tpl_sys")
    usr_msg = st.text_input("User role", value="What is in tickets.csv?", key="tpl_usr")
    messages = [{"role": "system", "content": sys_msg}, {"role": "user", "content": usr_msg}]

    if st.button("Show formatted prompt"):
        if choice == PROVIDERS[0] and local_server_ready():
            try:
                with st.spinner("Formatting chat template..."):
                    response = httpx.post(
                        f"{LOCAL_SERVER_URL}/apply-template",
                        json={"messages": messages},
                        timeout=5.0,
                    )
                response.raise_for_status()
                rendered = response.json().get("prompt", "")
                st.caption("Source: **Live Qwen /apply-template**")
                st.code(rendered, language="text")
                return
            except Exception as error:
                st.warning(f"Live template call failed ({error}). Showing recorded Qwen ChatML format.")

        fallback = (
            f"<|im_start|>system\n{sys_msg}<|im_end|>\n"
            f"<|im_start|>user\n{usr_msg}<|im_end|>\n"
            "<|im_start|>assistant\n"
        )
        st.caption("Source: **Recorded Qwen ChatML template** (start Local Qwen for live /apply-template)")
        st.code(fallback, language="text")


def main():
    """Configure page layout and render the four Chapter 1 tabs."""
    st.set_page_config(page_title="Ch 1 · Inside an LLM", layout="wide")
    st.title("Chapter 1: Inside an LLM")
    st.caption("Explore tokens, stopping rules, real next-token odds, and the prompt text the model actually reads.")
    choice = sidebar_provider()
    t1, t2, t3, t4 = st.tabs(["1. Tokens", "2. Ask & Stop", "3. Odds & 10 Tries", "4. What It Reads"])
    with t1:
        tab_tokens(choice)
    with t2:
        tab_ask(choice)
    with t3:
        tab_odds(choice)
    with t4:
        tab_template(choice)


if __name__ == "__main__":
    main()
