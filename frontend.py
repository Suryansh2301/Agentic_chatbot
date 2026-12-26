
import streamlit as st

from backend import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid


# utility function
def generate_thread_id():
    thread_id = uuid.uuid4()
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
    }}).values['messages']




st.set_page_config(page_title="LangGraph AI Chatbot",page_icon="💻",layout="centered")

st.title("💻 AI Assistant")


# SESSION HISTORY Setup
if "history" not in st.session_state:
    st.session_state.history = []


if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()


add_thread( st.session_state['thread_id'])



# Sidebar UI
st.sidebar.title('ChatBot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('Chats')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)): # make a string of thread id 
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id) 

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'

            temp_messages.append({
                'role': role,
                'content' : msg.content
            })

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
