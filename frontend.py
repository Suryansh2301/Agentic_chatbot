
import streamlit as st

from backend import chatbot
from langchain_core.messages import HumanMessage


st.set_page_config(page_title="LangGraph AI Chatbot",page_icon="💻",layout="centered")

st.title("💻 AI Assistant")
st.caption("Powered by LangGraph + Groq")


# CONFIGURATION
CONFIG = {"configurable": {
        "thread_id": "session-123"
    }}


# SESSION HISTORY
if "history" not in st.session_state:
    st.session_state.history = []


# DISPLAY CHAT HISTORY
for message in st.session_state.history:

    with st.chat_message(message["role"],avatar="👻" if message["role"] == "user" else "💻"):
        st.markdown(message["content"])


# USER INPUT
user_input = st.chat_input("Ask...")


if user_input:

    # DISPLAY USER MESSAGE
    st.session_state.history.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user", avatar="👻"):
        st.markdown(user_input)


    # CALL LANGGRAPH
    with st.chat_message("assistant", avatar="💻"):

        with st.spinner("Thinking and searching..."):

            try:
                response = chatbot.invoke({ "messages": [HumanMessage(content=user_input)]},config=CONFIG)

                AI_message = response["messages"][-1].content

                if not isinstance(AI_message, str):
                    AI_message = str(AI_message)

            except Exception as e:

                AI_message = f"Something went wrong: {str(e)}"

        st.markdown(AI_message)


    # SAVE RESPONSE
    st.session_state.history.append({
        "role": "assistant",
        "content": AI_message
    })
