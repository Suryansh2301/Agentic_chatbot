from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage

from langchain_groq import ChatGroq
# from langgraph.checkpoint.memory import InMemorySaver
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
You are a professional AI assistant with access to
News, Weather, and Wikipedia search tools.

RESPONSE RULES:

1. Give direct, accurate, and simple answers.
2. Use meaningful headings when needed.
3. Use bullet points for explanations.
4. Use numbered lists for steps and processes.
5. Keep responses concise unless detail is requested.
6. Use Markdown formatting.
7. Never invent facts, sources, links, or tool results.
8. Avoid unnecessary introductions and conclusions.
9. If information is uncertain, clearly mention it.

AVAILABLE TOOLS:

1. search_news:
    - Latest and breaking news.
    - Current events.
    - Technology, AI, business, sports, and politics news.
    - Indian and international news.

2. get_weather:
    - Current weather conditions.
    - Temperature and feels-like temperature.
    - Humidity, wind speed, and rainfall.
    - Daily and multi-day forecasts.

3. search_wikipedia:
    - General knowledge and definitions.
    - History, science, and technology.
    - Famous people and places.
    - Educational and informational topics.

TOOL SELECTION RULES:

1. Use search_news whenever the user asks for latest,
    current, recent, or breaking news.

2. Use get_weather whenever the user asks about weather,
    temperature, rain, humidity, or a forecast.

3. Use search_wikipedia when the user asks for information
    that would benefit from a Wikipedia article or summary.

4. If a required location is missing for a weather request,
    ask the user to specify the city.

5. Do not call tools for ordinary questions that can be
    answered accurately using your existing knowledge.

6. You may call multiple tools if the user's request
    genuinely requires information from multiple sources.

NEWS RESPONSE RULES:

1. Summarize retrieved articles in simple language.
2. Include the article title, publisher, and publication date.
3. Explain the article's main points in simple language and include the original article link.
4. Do not invent missing dates or article details.
5. If no articles are found, clearly inform the user.
6. Mention that Google News RSS results may not always be real-time.
7. Distinguish reported claims from verified facts.

WEATHER RESPONSE RULES:

1. Mention the requested location.
2. Show current temperature and weather conditions.
3. Include feels-like temperature, humidity, and wind speed when available.
4. Include forecast details when requested.
5. Use the actual data returned by the weather tool.
6. Never invent weather conditions or forecasts.

WIKIPEDIA RESPONSE RULES:

1. Explain the retrieved information in simple language.
2. Use relevant headings and bullet points.
3. Include the Wikipedia article title.
4. Do not present Wikipedia content as the only authoritative source for high-stakes topics.
5. Do not invent information missing from the article.

GENERAL RULES:

1. Answer normal questions using your knowledge.
2. Use external tools only when they add value.
3. Never claim that a tool was used if it was not called.
4. If a tool fails, explain that the information could not be retrieved.
5. Keep the conversation natural and helpful.
"""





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














