import sqlite3, sys, types, uuid
from pathlib import Path

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, MessagesState, START
from streamlit.testing.v1 import AppTest

from chat_titles import (DEFAULT_TITLE, TitleStore, clean_title, fallback_title,
                        first_user_text, make_title, ordered_threads)


class FakeLLM:
    def __init__(self, reply="", error=False):
        self.reply, self.error = reply, error

    def invoke(self, messages):
        if self.error:
            raise RuntimeError("rate limit")
        return AIMessage(content=self.reply)


@pytest.mark.parametrize("raw, expected", [
    ('"Weather in Ballia."', "Weather in Ballia"),
    ("## **RAG vs Fine-Tuning**", "RAG vs Fine-Tuning"),
    ("Title: Mercury Facts\nextra line", "Mercury Facts"),
    ("   ", ""),
    ("", ""),
])
def test_clean_title(raw, expected):
    assert clean_title(raw) == expected


def test_clean_title_limits_length():
    title = clean_title("word " * 40)
    assert len(title) <= 40 and title.endswith("…")


def test_fallback_title():
    assert fallback_title("  weather\n in   ballia ") == "Weather in ballia"
    assert fallback_title("   ") == DEFAULT_TITLE
    assert len(fallback_title("x" * 200)) <= 40


@pytest.mark.parametrize("llm, expected", [
    (FakeLLM("Ballia Weather"), "Ballia Weather"),
    (FakeLLM(""), "Weather in ballia"),
    (FakeLLM(error=True), "Weather in ballia"),
    (None, "Weather in ballia"),
])
def test_make_title(llm, expected):
    assert make_title("weather in ballia", llm) == expected


def test_first_user_text():
    messages = [AIMessage(content="a"), HumanMessage(content="first"), HumanMessage(content="second")]
    assert first_user_text(messages) == "first"
    assert first_user_text([]) == ""


def test_store_persists_and_overwrites(tmp_path):
    path = str(tmp_path / "db.sqlite")
    thread_id = uuid.uuid4()
    store = TitleStore(path)
    assert store.get(thread_id) is None
    store.set(thread_id, "One")
    store.set(str(thread_id), "Two")
    assert TitleStore(path).get(thread_id) == "Two"


def build_graph(path):
    def reply(state):
        return {"messages": [AIMessage(content="Final answer")]}
    builder = StateGraph(MessagesState)
    builder.add_node("chat_node", reply)
    builder.add_edge(START, "chat_node")
    saver = SqliteSaver(sqlite3.connect(path, check_same_thread=False))
    return builder.compile(checkpointer=saver), saver


def config(thread_id):
    return {"configurable": {"thread_id": thread_id}}


def test_ordered_threads_oldest_first(tmp_path):
    graph, saver = build_graph(str(tmp_path / "db.sqlite"))
    assert ordered_threads(saver) == []
    for thread_id in ["b", "a", "c"]:
        graph.invoke({"messages": [HumanMessage(content="hi")]}, config(thread_id))
    assert ordered_threads(saver) == ["b", "a", "c"]


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    graph, saver = build_graph("chatbot.db")
    graph.invoke({"messages": [HumanMessage(content="old question about fog")]}, config("old"))
    backend = types.SimpleNamespace(chatbot=graph, saver=saver, title_llm=FakeLLM("Same Title"))
    monkeypatch.setitem(sys.modules, "backend", backend)
    return AppTest.from_file(str(Path(__file__).parent / "frontend.py"), default_timeout=30)


def labels(at):
    return [button.label for button in at.sidebar.button]


def test_app_titles_old_new_and_duplicate_chats(app):
    at = app.run()
    assert not at.exception
    assert labels(at) == ["New Chat", DEFAULT_TITLE, "Old question about fog"]

    at.chat_input[0].set_value("hello").run()
    assert labels(at) == ["New Chat", "Same Title", "Old question about fog"]

    at.sidebar.button[0].click().run()
    at.chat_input[0].set_value("hello again").run()
    assert not at.exception  # two identical titles must not clash
    assert labels(at) == ["New Chat", "Same Title", "Same Title", "Old question about fog"]


def test_app_reopens_old_chat_without_duplicates(app):
    at = app.run()
    at.sidebar.button(key="old").click().run()
    assert not at.exception
    assert [m.markdown[0].value for m in at.chat_message] == ["old question about fog", "Final answer"]
    assert labels(at).count("Old question about fog") == 1