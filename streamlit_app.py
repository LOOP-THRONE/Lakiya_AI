import json
import uuid
import streamlit as st
import streamlit.components.v1 as components
from brain import ask_ai, reset_session

st.set_page_config(page_title="Lakiya AI • Xmas", page_icon="🎄", layout="centered")

st.markdown(
    """
    <style>
      @keyframes floatGlow {
        0%, 100% { box-shadow: 0 0 18px rgba(230, 57, 70, 0.22); }
        50% { box-shadow: 0 0 30px rgba(255, 215, 0, 0.35); }
      }
      @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
      }
      .xmas-hero {
        background: linear-gradient(135deg, rgba(185, 28, 28, 0.32), rgba(20, 83, 45, 0.42));
        border: 1px solid rgba(250, 204, 21, 0.35);
        border-radius: 18px;
        padding: 18px 20px;
        margin-bottom: 14px;
        animation: floatGlow 4s ease-in-out infinite, fadeSlideUp 0.5s ease-out;
      }
      .xmas-title {
        font-size: 1.9rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff, #fde047, #fca5a5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
      }
      .xmas-sub {
        color: #e2e8f0;
        font-size: 0.92rem;
        margin-top: 4px;
      }
      [data-testid="stChatMessage"] {
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        animation: fadeSlideUp 0.28s ease-out;
      }
      [data-testid="stChatInput"] > div {
        border-top: 2px solid #ef4444 !important;
        box-shadow: 0 -6px 0 -2px rgba(255, 255, 255, 0.72) !important;
      }
      .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(250, 204, 21, 0.4);
        transition: transform 0.15s ease, filter 0.15s ease;
      }
      .stButton > button:hover {
        transform: translateY(-1px);
        filter: brightness(1.08);
      }
      .lakiya-snow-dots {
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 99990;
        background-image:
          radial-gradient(1.5px 1.5px at 8% 12%, rgba(255,255,255,0.75) 50%, transparent 55%),
          radial-gradient(1.2px 1.2px at 22% 38%, rgba(255,255,255,0.55) 50%, transparent 55%),
          radial-gradient(2px 2px at 36% 18%, rgba(255,255,255,0.8) 50%, transparent 55%),
          radial-gradient(1.3px 1.3px at 54% 64%, rgba(255,255,255,0.5) 50%, transparent 55%),
          radial-gradient(1.8px 1.8px at 68% 28%, rgba(255,255,255,0.7) 50%, transparent 55%),
          radial-gradient(1.2px 1.2px at 83% 52%, rgba(255,255,255,0.6) 50%, transparent 55%),
          radial-gradient(1.6px 1.6px at 92% 16%, rgba(255,255,255,0.65) 50%, transparent 55%);
        background-size: 260px 260px;
        animation: lakiyaSnowFall 14s linear infinite;
      }
      @keyframes lakiyaSnowFall {
        0%   { background-position: 0px 0px; }
        100% { background-position: 45px 260px; }
      }
    </style>
    <div class="lakiya-snow-dots"></div>
    """,
    unsafe_allow_html=True,
)

# Session ID via URL query param (so bookmarking/reopening keeps the same thread key)
query_sid = st.query_params.get("s")
if not query_sid:
    query_sid = f"web_{uuid.uuid4().hex[:10]}"
    st.query_params["s"] = query_sid

st.session_state.session_id = query_sid

if "messages" not in st.session_state:
    st.session_state.messages = []

# Sync messages to browser localStorage (best-effort; works when same-origin/allowed)
storage_key = f"lakiya_ai_chat_{st.session_state.session_id}"
payload_json = json.dumps(st.session_state.messages[-80:], ensure_ascii=False)

components.html(
    f"""
    <script>
    (function() {{
      const key = {json.dumps(storage_key)};
      const incoming = {payload_json};
      try {{
        const win = window.parent || window;
        const ls = win.localStorage;
        if (!ls) return;

        // If server state already has messages, persist them
        if (Array.isArray(incoming) && incoming.length > 0) {{
          ls.setItem(key, JSON.stringify(incoming));
        }} else {{
          // Restore saved messages into URL hash/query helper if present
          const saved = ls.getItem(key);
          if (saved) {{
            const parsed = JSON.parse(saved);
            if (Array.isArray(parsed) && parsed.length > 0) {{
              // Store a tiny preview flag in sessionStorage for debugging
              win.sessionStorage.setItem(key + "_count", String(parsed.length));
            }}
          }}
        }}
      }} catch (e) {{}}
    }})();
    </script>
    """,
    height=0,
)

st.markdown(
    """
    <div class="xmas-hero">
      <div class="xmas-title">🎄 Lakiya AI</div>
      <div class="xmas-sub">Merry Christmas! • Lakiya Plays Community Assistant</div>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2 = st.columns([1.4, 4])
with col1:
    if st.button("Reset Memory"):
        reset_session(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

prompt = st.chat_input("මොනවා හරි අහන්න...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Santa's AI is thinking..."):
            reply = ask_ai(st.session_state.session_id, prompt)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
