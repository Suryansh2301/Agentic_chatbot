
import streamlit as st

from backend import chatbot
from langchain_core.messages import HumanMessage


st.set_page_config(page_title="LangGraph AI Chatbot",page_icon="💻",layout="centered")

st.title("💻 AI Assistant")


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
                # add the streaming response to the chat message
                # when we use st.write_stream() → Displays the response + returns the complete response.
                AI_message = st.write_stream((
                                            message_chunk.content for message_chunk, metadata in chatbot.stream(
                                                    {"messages": [HumanMessage(content=user_input)]},
                                                    config=CONFIG,
                                                    stream_mode="messages",
                                                )
                                            ))
                # response = chatbot.invoke({ "messages": [HumanMessage(content=user_input)]},config=CONFIG)

                # AI_message = response["messages"][-1].content

                if not isinstance(AI_message, str):
                    AI_message = str(AI_message)

            except Exception as e:

                AI_message = f"Something went wrong: {str(e)}"
                st.error(AI_message)

        # st.markdown(AI_message) ## this will Displays the response again.


    # SAVE RESPONSE
    st.session_state.history.append({
        "role": "assistant",
        "content": AI_message
    })
