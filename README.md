# Agentic AI Chatbot 🤖

A conversational AI assistant built with **LangGraph, LangChain, Groq and Streamlit**. It decides when to call a tool for news, weather or Wikipedia, and saves your chats in SQLite.

## 🚀 Features

- **Tool calling**: picks the news, weather or Wikipedia tool based on the question.
- **Streaming replies**: shows the assistant’s answer as it is generated, without raw tool output.
- **Saved conversations**: LangGraph `SqliteSaver` keeps chats after a restart.
- **Auto chat titles**: names each new chat from its first message.
- **Tracing**: optional LangSmith monitoring of latency, tokens and cost.
- **Tests**: unit and integration tests that run without an API key.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core language |
| LangGraph | Agent workflow and memory |
| LangChain | Tools and LLM integration |
| Groq (`openai/gpt-oss-120b`) | Chat responses |
| Groq (`openai/gpt-oss-20b`) | Chat titles |
| Streamlit | User interface |
| SQLite | Chat history and titles |
| LangSmith | Tracing (optional) |
| pytest | Testing |

## 🔧 Tools

| Tool | Source | What it returns |
|---|---|---|
| `search_news` | Google News RSS | Up to 5 articles from the past day |
| `get_weather` | Open-Meteo | Current weather and a 3-day forecast |
| `search_wikipedia` | Wikipedia API | Up to 3 article summaries with links |

None of these tools needs an API key. Open-Meteo’s free access is for non-commercial use.

## 🧠 How It Works

```mermaid
flowchart LR
    U[User] --> F[Streamlit UI]
    F --> C[chat_node: Groq LLM]
    C -->|tool needed| T[tools]
    T --> C
    C -->|final answer| F
    C -.-> D[(SQLite)]
```

The model receives the system prompt and the last 10 messages of the chat.

## 📂 Project Structure

```text
Agentic_chatbot/
├── frontend.py             # Streamlit interface
├── backend.py              # LangGraph workflow and models
├── tools.py                # News tool
├── extra_tools.py          # Weather and Wikipedia tools
├── chat_titles.py          # Chat naming and ordering
├── stream_filter.py        # Hides tool output from the chat
├── test_chat_titles.py     # Title and app tests
├── test_stream_filter.py   # Streaming tests
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Setup

1. Clone the repository.

   ```bash
   git clone https://github.com/Suryansh2301/Agentic_chatbot.git
   cd Agentic_chatbot
   ```

2. Create and activate a virtual environment.

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # Linux / macOS
   ```

3. Install the dependencies.

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file with your [Groq API key](https://console.groq.com/keys).

   ```env
   GROQ_API_KEY=your_groq_api_key

   # Optional: LangSmith tracing
   LANGSMITH_TRACING=true
   LANGSMITH_API_KEY=your_langsmith_api_key
   LANGSMITH_PROJECT=agentic-chatbot
   ```

5. Run the app.

   ```bash
   streamlit run frontend.py
   ```

## 🧪 Tests

```bash
pip install pytest
python -m pytest -v
```

The tests use a fake model and a temporary database.

## 💬 Example Questions

- “What is the weather in xyz”
- “What are today’s top AI news stories?”
- “Give me a Wikipedia summary of the Transformer architecture.”
- “Explain the difference between RAG and fine-tuning.”

## ⚠️ Limitations

- News results may be delayed or include low-quality articles.
- Verify important information from an official source.
- Anyone using the same app instance can see all saved chats.

## 📌 Future Improvements

- Token-aware history trimming
- Better news filtering
- Rename and delete chats
- User login with separate chat histories
- Docker and cloud deployment

## 👨‍💻 Author

**Suryansh Kumar Pathak** · [GitHub](https://github.com/Suryansh2301)