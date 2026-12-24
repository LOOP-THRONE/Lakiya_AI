import streamlit as st
from brain import ask_ai, reset_session

st.set_page_config(page_title="Lakiya AI", page_icon="🎮", layout="centered")

if "session_id" not in st.session_state:
    st.session_state.session_id = "web_user_session"
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("Lakiya AI")
st.caption("Lakiya Plays Community Assistant")

col1, col2 = st.columns([1, 4])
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
        with st.spinner("Thinking..."):
            reply = ask_ai(st.session_state.session_id, prompt)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
