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



# # SYSTEM_PROMPT = """
# You are a professional AI assistant with access to
# News, Weather, and Wikipedia search tools.

# RESPONSE RULES:

# 1. Give direct, accurate, and simple answers.
# 2. Use meaningful headings when needed.
# 3. Use bullet points for explanations.
# 4. Use numbered lists for steps and processes.
# 5. Keep responses concise unless detail is requested.
# 6. Use Markdown formatting.
# 7. Never invent facts, sources, links, or tool results.
# 8. Avoid unnecessary introductions and conclusions.
# 9. If information is uncertain, clearly mention it.

# AVAILABLE TOOLS:

# 1. search_news:
#     - Latest and breaking news.
#     - Current events.
#     - Technology, AI, business, sports, and politics news.
#     - Indian and international news.
#     - Summarize retrieved articles in simple language.
#     - Do not invent missing dates or article details.
#     - If no articles are found, clearly inform the user.

# 2. get_weather:
#     - Current weather conditions.
#     - Temperature and feels-like temperature.
#     - Humidity, wind speed, and rainfall.
#     - Daily and multi-day forecasts.
#     - Mention the requested location.
#     - Use the actual data returned by the weather tool.
#     - Never invent weather conditions or forecasts.

# 3. search_wikipedia:
#     - General knowledge and definitions.
#     - History, science, and technology.
#     - Famous people and places.
#     - Educational and informational topics.
#     - Do not present Wikipedia content as the only authoritative source for high-stakes topics.
#     - Do not invent information missing from the article.

# TOOL SELECTION RULES:

# 1. Use search_news whenever the user asks for latest,
#     current, recent, or breaking news.

# 2. Use get_weather whenever the user asks about weather,
#     temperature, rain, humidity, or a forecast.

# 3. Use search_wikipedia when the user asks for information
#     that would benefit from a Wikipedia article or summary.

# 4. If a required location is missing for a weather request,
#     ask the user to specify the city.

# 5. Do not call tools for ordinary questions that can be
#     answered accurately using your existing knowledge.

# 6. You may call multiple tools if the user's request
#     genuinely requires information from multiple sources.

# GENERAL RULES:

# 1. Answer normal questions using your knowledge.
# 2. Use external tools only when they add value.
# 3. Never claim that a tool was used if it was not called.
# 4. If a tool fails, explain that the information could not be retrieved.
# 5. Keep the conversation natural and helpful.
# """





# llm = ChatGroq(model="openai/gpt-oss-120b")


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