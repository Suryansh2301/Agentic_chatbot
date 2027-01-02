"""Auto-generated names for chat threads."""
import re
import sqlite3

from langchain_core.messages import HumanMessage, SystemMessage

DEFAULT_TITLE = "New chat"
MAX_LENGTH = 40
TITLE_PROMPT = (
    "Write a 2 to 5 word title for a chat that starts with the user's message. "
    "Reply with the title only. Do not answer the message."
)


def _shorten(text: str) -> str:
    if len(text) <= MAX_LENGTH:
        return text
    return text[: MAX_LENGTH - 1].rstrip() + "…"


def clean_title(raw: str) -> str:
    lines = raw.strip().splitlines()
    if not lines:
        return ""
    title = re.sub(r"^title\s*:\s*", "", lines[0].strip(" #*"), flags=re.I)
    return _shorten(title.strip(" \"'`*#."))


def fallback_title(text: str) -> str:
    text = " ".join(text.split())
    return _shorten(text[0].upper() + text[1:]) if text else DEFAULT_TITLE


def make_title(text: str, llm=None) -> str:
    """Ask the LLM for a title; fall back to the message itself."""
    if llm is not None:
        try:
            reply = llm.invoke([SystemMessage(content=TITLE_PROMPT),
                                HumanMessage(content=text[:500])])
            title = clean_title(reply.content)
            if title:
                return title
        except Exception:  # a title must never break the chat
            pass
    return fallback_title(text)


def first_user_text(messages) -> str:
    return next((m.content for m in messages if isinstance(m, HumanMessage)), "")


def ordered_threads(saver) -> list:
    """Thread IDs, least recently used first."""
    newest_first = dict.fromkeys(
        c.config["configurable"]["thread_id"] for c in saver.list(None)
    )
    return list(newest_first)[::-1]


class TitleStore:
    def __init__(self, path: str = "chatbot.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        with self.conn:
            self.conn.execute(
                "CREATE TABLE IF NOT EXISTS chat_titles "
                "(thread_id TEXT PRIMARY KEY, title TEXT NOT NULL)"
            )

    def get(self, thread_id):
        row = self.conn.execute(
            "SELECT title FROM chat_titles WHERE thread_id = ?", (str(thread_id),)
        ).fetchone()
        return row[0] if row else None

    def set(self, thread_id, title: str):
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO chat_titles VALUES (?, ?)", (str(thread_id), title)
            )