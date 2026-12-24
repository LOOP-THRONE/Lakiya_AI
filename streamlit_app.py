import streamlit as st
from brain import ask_ai, reset_session

st.set_page_config(page_title="Lakiya AI • Xmas", page_icon="🎄", layout="centered")

# Optional: first-load snow effect (button එකකිනුත් trigger කරන්න පුළුවන්)
if "xmas_snow_shown" not in st.session_state:
    st.session_state.xmas_snow_shown = True
    st.snow()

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
      .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(250, 204, 21, 0.4);
        transition: transform 0.15s ease, filter 0.15s ease;
      }
      .stButton > button:hover {
        transform: translateY(-1px);
        filter: brightness(1.08);
      }
    </style>
    """,
    unsafe_allow_html=True,
)

if "session_id" not in st.session_state:
    st.session_state.session_id = "web_user_session"
if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown(
    """
    <div class="xmas-hero">
      <div class="xmas-title">🎄 Lakiya AI</div>
      <div class="xmas-sub">Merry Christmas! • Lakiya Plays Community Assistant</div>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns([1.4, 1.4, 3])
with col1:
    if st.button("Reset Memory"):
        reset_session(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()
with col2:
    if st.button("❄️ Snow"):
        st.snow()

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
