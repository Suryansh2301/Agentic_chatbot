import streamlit as st
from backend import chatbot
from langchain_core.messages import HumanMessage

# configuration 
thread_id = "session-123"
CONFIG = {'configurable': {'thread_id' : thread_id}}


# st.session_state -> dict to store the conversation history across reruns of the app
if "history" not in st.session_state:
    st.session_state.history = []
history = st.session_state.history

# loading the conversation history from the session state

for message in history:
    if message["role"] == "user":
        with st.chat_message('user', avatar="👻"):
            st.text(message["content"])
    else:
        with st.chat_message('assistant', avatar="💻"):
            st.text(message["content"])



user_input = st.chat_input("Type your")

if user_input:

    # first add the message to the chat history
    history.append({"role": "user", "content": user_input})
    with st.chat_message('user', avatar="👻"):
        st.text(user_input)

    # call the model and get the response
    response = chatbot.invoke({
        'messages': [HumanMessage(content= user_input)]
    },config=CONFIG)

    AI_message = response['messages'][-1].content


    # first add the message to the chat history
    history.append({"role": "assistant", "content": AI_message})
    with st.chat_message('assistant', avatar="💻"):
        st.text(AI_message)


