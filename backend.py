from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage

load_dotenv()



SYSTEM_PROMPT = """
You are a professional AI assistant.

RESPONSE RULES:

1. Give direct, accurate and easy-to-understand answers.
2. Use simple, natural language.
3. Organize answers with meaningful headings.
4. Use bullet points for explanations.
5. All headings must be in bold.
6. Use numbered lists for steps and processes.
7. Use tables only when comparing multiple items.
8. Use code blocks for programming examples.
9. Highlight important keywords using bold text.
10. Avoid unnecessary introductions and conclusions.
11. Do not repeat the same information.
12. Keep answers concise unless the user asks for detail.
13. Include practical examples when they improve understanding.

RESPONSE STRUCTURE:

For general questions:
- Short definition
- Important points
- Example
- Summary (only when useful)

For technical questions:
- Explanation
- How it works
- Code example (if required)
- Practical application

Do not force every section into every answer.
Avoid excessive emojis and unnecessary formatting.
"""



# llm = ChatGroq(model="openai/gpt-oss-120b")


llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0.3,
    max_tokens=2048
)

# Model	                 Best use case
# qwen/qwen3.8-27b	    General conversation, structured answers, reasoning
# openai/gpt-oss-120b	Complex reasoning, detailed explanations, coding
# openai/gpt-oss-20b	Faster responses, everyday chatbot conversations

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def chat_node(state: ChatState) -> ChatState:

    messages =[ 
        SystemMessage(content=SYSTEM_PROMPT)
        ] + state["messages"]


    response = llm.invoke(messages)
    messages.append(response)

    return {
        "messages": messages
        }

# checkpoint saver
saver = InMemorySaver()

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)


chatbot = graph.compile(checkpointer=saver)
