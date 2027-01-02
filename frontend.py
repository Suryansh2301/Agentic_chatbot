import streamlit as st

import backend
from backend import chatbot, saver
from chat_titles import (DEFAULT_TITLE, TitleStore, first_user_text, fallback_title,
                         make_title, ordered_threads)
from stream_filter import stream_reply, visible_text
from langchain_core.messages import HumanMessage
import uuid


# utility function
def generate_thread_id():
    thread_id = str(uuid.uuid4())  # same type as IDs read from the database
    return thread_id


def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] =  thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state.history = []


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def load_conversation(thread_id):
    return chatbot.get_state(config={"configurable": {
        "thread_id": thread_id,
    }}).values.get('messages', [])


def get_title(thread_id):
    title = titles.get(thread_id)
    if title is None:
        # Older chats: name them from their first message (no LLM call)
        text = first_user_text(load_conversation(thread_id))
        if not text:
            return DEFAULT_TITLE
        title = fallback_title(text)
        titles.set(thread_id, title)
    return title


titles = TitleStore()


st.set_page_config(page_title="LangGraph AI Chatbot",page_icon="💻",layout="centered")

st.title("💻 AI Assistant")


# SESSION HISTORY Setup
if "history" not in st.session_state:
    st.session_state.history = []


if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = ordered_threads(saver)


add_thread( st.session_state['thread_id'])



# Sidebar UI
st.sidebar.title('ChatBot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('Chats')

for thread_id in st.session_state['chat_threads'][::-1]:
    # key keeps buttons unique even when two chats share a title
    if st.sidebar.button(get_title(thread_id), key=thread_id):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id) 

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role, content = 'user', msg.content
            else:
                role, content = 'assistant', visible_text(msg)

            if content:  # skip tool output and empty tool-call messages
                temp_messages.append({'role': role, 'content': content})

        st.session_state.history = temp_messages




# DISPLAY CHAT HISTORY
for message in st.session_state.history:

    with st.chat_message(message["role"],avatar="👻" if message["role"] == "user" else "💻"):
        st.markdown(message["content"])


# USER INPUT
user_input = st.chat_input("Ask...")

# CONFIGURATION
CONFIG = {"configurable": {
        # "thread_id": "session-123" # hard coded thread_id
        "thread_id": st.session_state['thread_id'] # dynemic thread_id
    }}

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
                AI_message = st.write_stream(stream_reply(
                    chatbot,
                    {"messages": [HumanMessage(content=user_input)]},
                    CONFIG,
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

    # NAME THE CHAT after its first message, then refresh the sidebar
    if titles.get(st.session_state['thread_id']) is None:
        titles.set(st.session_state['thread_id'],
                make_title(user_input, getattr(backend, "title_llm", None)))
        st.rerun()