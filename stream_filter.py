from langchain_core.messages import AIMessage


def visible_text(message) -> str:
    """Return only the assistant text that should appear in the chat."""
    if not isinstance(message, AIMessage):  # AIMessageChunk is a subclass
        return ""
    if isinstance(message.content, str):
        return message.content
    parts = []
    for block in message.content:
        if isinstance(block, str):
            parts.append(block)
        elif block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "".join(parts)


def stream_reply(graph, inputs, config):
    """Yield assistant text from a LangGraph run, skipping tool output."""
    for message, _metadata in graph.stream(inputs, config=config, stream_mode="messages"):
        text = visible_text(message)
        if text:
            yield text