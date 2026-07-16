import streamlit as st
from agent import run_agent

st.title("Card Support Agent")
st.caption("A RAG + tool-calling agent demo, built on Gemini")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_interaction_id" not in st.session_state:
    st.session_state.last_interaction_id = None

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_input = st.chat_input("Ask about your card...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                answer, new_id = run_agent(
                    user_input,
                    previous_interaction_id = st.session_state.last_interaction_id,
                    verbose = False
                )
            except Exception as e:
                if "ratelimit" in type(e).__name__.lower() or "rate limit" in str(e).lower():
                    st.error("You have hit the daily free limit for Gemini. Please try again tomorrow.")
                else:
                    st.erro(f"Something went wrong: {e}")
                answer = None

        if answer is not None:
            st.write(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.session_state.last_interaction_id = new_id