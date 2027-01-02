import pytest
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from stream_filter import visible_text, stream_reply


@pytest.mark.parametrize("message, expected", [
    (AIMessage(content="hello"), "hello"),
    (AIMessageChunk(content="hel"), "hel"),
    (ToolMessage(content="Weather report", tool_call_id="1"), ""),
    (HumanMessage(content="hi"), ""),
    (SystemMessage(content="rules"), ""),
    (AIMessage(content=""), ""),
    (AIMessage(content=[]), ""),
    (AIMessage(content=[{"type": "text", "text": "a"}, {"type": "reasoning", "reasoning": "x"}, "b"]), "ab"),
])
def test_visible_text(message, expected):
    assert visible_text(message) == expected


def test_stream_reply_hides_tool_output_in_real_graph():
    def call_tool(state):
        return {"messages": [AIMessage(content="", tool_calls=[{"name": "w", "args": {}, "id": "1"}])]}

    def tool(state):
        return {"messages": [ToolMessage(content="RAW DUMP", tool_call_id="1")]}

    def answer(state):
        return {"messages": [AIMessage(content="Final answer")]}

    builder = StateGraph(MessagesState)
    builder.add_node("call", call_tool)
    builder.add_node("tools", tool)
    builder.add_node("answer", answer)
    builder.add_edge(START, "call")
    builder.add_edge("call", "tools")
    builder.add_edge("tools", "answer")
    builder.add_edge("answer", END)

    out = "".join(stream_reply(builder.compile(), {"messages": [HumanMessage(content="q")]}, {}))
    assert out == "Final answer"