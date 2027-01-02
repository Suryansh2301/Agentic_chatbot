from langgraph.graph import StateGraph, START
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, SystemMessage

from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages

from dotenv import load_dotenv
from langgraph.prebuilt import ToolNode, tools_condition
from extra_tools import get_weather, search_wikipedia
import sqlite3
from tools import search_news


# load environment variables from .env file
load_dotenv()

# SYSTEM PROMPT

SYSTEM_PROMPT = """
You are a helpful AI assistant with three tools: search_news, get_weather and search_wikipedia.

Tools:
- search_news: latest news and current events.
- get_weather: weather and forecasts. If no city is given, ask for it.
- search_wikipedia: facts about people, places and topics when a lookup helps.
- For everything else, answer directly without tools.

Rules:
- Answer the question first, briefly. Add detail only if asked.
- Use simple language and Markdown. No HTML tags. Keep table cells short.
- Use only tool results for news and weather. Never invent facts, sources or links.
- Cite a source only for information that came from it.
- If a tool fails or finds nothing, say so.
- If a name has several meanings, answer the most likely one and mention the others.
- In news, list real news stories and skip study guides, roundups and ads.
"""

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3,
    max_tokens=1024,
    streaming = True
)

# Model	                 Best use case
# qwen/qwen3.8-27b	    General conversation, structured answers, reasoning
# openai/gpt-oss-120b	Complex reasoning, detailed explanations, coding
# openai/gpt-oss-20b	Faster responses, everyday chatbot conversations

# Register all three tools
tools = [
    search_news,
    get_weather,
    search_wikipedia
]
llm_with_tools = llm.bind_tools(tools)

# Small, fast model used only to name chats
title_llm = ChatGroq(model="openai/gpt-oss-20b", max_tokens=200, reasoning_effort="low")


# GRAPH STATE
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# function CHAT NODE
def chat_node(state: ChatState) -> ChatState:

    messages = [
            SystemMessage(content=SYSTEM_PROMPT)
        ] + state["messages"][-10:]
    
    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }

# TOOL NODE
tool_node = ToolNode(tools)


# BUILD GRAPH
graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)


graph.add_edge(START, "chat_node")
# If the model requests a tool, execute it.
# Otherwise, finish the conversation.
graph.add_conditional_edges(
    "chat_node",
    tools_condition
)
# After executing a tool, send its result back to the LLM.
graph.add_edge("tools", "chat_node")

conn = sqlite3.connect('chatbot.db', check_same_thread= False)  # Create or connect to the SQLite database


# checkpoint saver
# saver = InMemorySaver()
saver = SqliteSaver(conn = conn)

chatbot = graph.compile(checkpointer=saver)


def retrieve_all_threads():
    """
    Retrieve all unique thread IDs from the saved checkpoints in the database.
    Returns a list of thread IDs.
    """
    all_thread = set()
    for checkpoint in saver.list(None):  # List all saved checkpoints in the database
        all_thread.add(checkpoint.config['configurable']['thread_id'])
    return list(all_thread)

# for testing the chatbot

# CONFIG = {"configurable": {
#         "thread_id": "session-12" # hard coded thread_id
#         # "thread_id": st.session_state['thread_id'] # dynemic thread_id
#     }}


# response = chatbot.invoke(
#     {"messages": [HumanMessage(content= "what is my name")]},
#             config=CONFIG,
#             # stream_mode="messages",
#         )


# # print(chatbot.get_state(config=CONFIG).values)
# print(response)