import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(page_title="HR Chatbot", page_icon="💬")
st.title("💬 HR Chatbot")
st.caption("Answers are based only on the Employee Handbook + shows sources.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

user_msg = st.chat_input("Ask an HR question...")

if user_msg:
    st.session_state.messages.append({"role": "user", "content": user_msg})
    with st.chat_message("user"):
        st.markdown(user_msg)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            r = requests.post(API_URL, json={"message": user_msg}, timeout=120)
            data = r.json()

            answer = data.get("answer", "")
            sources = data.get("sources", [])

            st.markdown(answer)

            if sources:
                st.divider()
                st.subheader("Sources")
                for i, s in enumerate(sources, start=1):
                    st.markdown(f"**{i}. {s.get('file')} — Page: {s.get('page')}**")
                    st.caption(s.get("snippet", ""))
