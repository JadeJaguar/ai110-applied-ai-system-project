import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from src.agent import get_recommendations
from src.logger import get_logger
from src.memory import ConversationMemory

logger = get_logger("app")

st.set_page_config(page_title="VibeFinder 2.0", page_icon="🎧", layout="centered")

# --- Session state ---
if "memory" not in st.session_state:
    st.session_state.memory = ConversationMemory()
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Header ---
st.title("🎧 VibeFinder 2.0")
st.caption("Describe what you want to hear and I'll find the right songs. Follow up to refine.")

# --- Sidebar ---
with st.sidebar:
    st.header("How it works")
    st.write(
        "VibeFinder uses **Gemini 2.0 Flash** to reason over a 20-song catalog. "
        "Describe your mood, activity, or vibe in plain language — no dropdowns needed."
    )
    st.divider()
    st.write("**Tips**")
    st.write("- Try: *'something chill for studying'*")
    st.write("- Try: *'high energy music for a workout'*")
    st.write("- Follow up: *'make it more acoustic'*")
    st.divider()
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.memory.clear()
        st.session_state.messages = []
        logger.info("Conversation cleared by user")
        st.rerun()
    st.caption("VibeFinder 2.0 · AI Engineering · Module 5")

# --- Chat history display ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Input ---
user_input = st.chat_input("Describe what you want to hear...")

if user_input:
    logger.info("User input: %s", user_input)

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Finding your vibe..."):
            try:
                result, raw = get_recommendations(
                    user_input, st.session_state.memory.get_history()
                )

                # Update conversation memory
                st.session_state.memory.add_user(user_input)
                st.session_state.memory.add_assistant(raw)

                # Conflict warning
                if result.get("conflict_warning"):
                    st.warning(f"⚠️ {result['conflict_warning']}")

                # Parse error fallback
                if result.get("parse_error"):
                    st.error("Couldn't parse the response. Try rephrasing your request.")
                    logger.warning("Parse error shown to user | raw=%.200s", result.get("raw", ""))
                else:
                    recs = result.get("recommendations", [])
                    if not recs:
                        st.write("No recommendations found. Try a different description.")
                    else:
                        for rec in recs:
                            with st.container(border=True):
                                st.markdown(f"**{rec['rank']}. {rec['title']}** — *{rec['artist']}*")
                                st.caption(f"🎸 {rec.get('genre', '—')}  ·  🌙 {rec.get('mood', '—')}")
                                st.write(rec.get("reason", ""))

                # Build a plain-text version for message history
                display_lines = []
                if result.get("conflict_warning"):
                    display_lines.append(f"⚠️ {result['conflict_warning']}\n")
                for rec in result.get("recommendations", []):
                    display_lines.append(
                        f"**{rec['rank']}. {rec['title']}** — *{rec['artist']}*  \n"
                        f"🎸 {rec.get('genre', '—')} · 🌙 {rec.get('mood', '—')}  \n"
                        f"{rec.get('reason', '')}"
                    )
                st.session_state.messages.append(
                    {"role": "assistant", "content": "\n\n".join(display_lines)}
                )

            except ValueError as exc:
                st.error(str(exc))
                logger.error("Config error: %s", exc)
            except Exception as exc:
                st.error(f"Something went wrong: {exc}")
                logger.error("Unhandled app error: %s", exc)
