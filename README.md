# Agentic AI Chatbot 🤖

An AI-powered conversational chatbot built using **LangGraph, LangChain, Groq, and Streamlit**. It supports intelligent conversations, maintains chat history, and uses external tools to retrieve current information about news, weather, and general knowledge.

## 🚀 Features

- **AI-powered conversations** using Groq LLMs.
- **LangGraph workflow** for managing conversations and tool execution.
- **Conversation history** using LangGraph checkpoint memory.
- **News Search Agent** – Fetches recent news using Google News RSS.
- **Weather Agent** – Retrieves current weather conditions and forecasts using Open-Meteo.
- **Wikipedia Agent** – Searches Wikipedia articles and retrieves summaries.
- **Tool Calling** – Automatically selects appropriate tools based on user queries.
- **Streamlit Interface** – Interactive chat interface.
- **Structured Responses** – Clear, concise, and Markdown-formatted answers.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Agent workflow and state management |
| LangChain | LLM integration and tool creation |
| Groq API | LLM inference |
| Streamlit | Interactive chatbot interface |
| Google News RSS | Recent news retrieval |
| Open-Meteo API | Weather information and forecasts |
| Wikipedia API | Knowledge and article search |
| Requests | HTTP requests |
| Feedparser | RSS feed parsing |

## 🤖 Available AI Tools

### 1. News Search Agent
- Searches recent Indian and international news.
- Retrieves technology, AI, business, sports, and other news.
- Provides article titles, publishers, dates, and links.
- Uses Google News RSS without requiring an API key.

### 2. Weather Agent
- Retrieves current weather conditions.
- Provides temperature and feels-like temperature.
- Shows humidity, wind speed, and precipitation.
- Provides a three-day weather forecast.
- Uses Open-Meteo without requiring an API key for non-commercial use.

### 3. Wikipedia Agent
- Searches relevant Wikipedia articles.
- Retrieves article summaries.
- Provides information about science, technology, history, people, and places.
- Includes Wikipedia article links.

## 📂 Project Structure

```text
Agentic_chatbot/
├── assets/
│   └── architecture.png
├── frontend.py          # Streamlit chatbot interface
├── backend.py           # LangGraph workflow and Groq LLM
├── tools.py             # Google News RSS search tool
├── extra_tools.py       # Weather and Wikipedia tools
├── .env                 # Groq API key
├── requirements.txt     # Project dependencies
└── README.md            # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Suryansh2301/Agentic_chatbot.git

cd Agentic_chatbot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Alternatively, install the dependencies directly:

```bash
pip install streamlit langchain langchain-core langchain-groq langgraph python-dotenv requests feedparser
```

### 4. Configure Groq API Key

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/keys).

### 5. Run the application

```bash
streamlit run frontend.py
```

Open the local URL provided by Streamlit in your browser.

## 🧠 How It Works

1. The user enters a message through the Streamlit interface.
2. The frontend sends the message to the LangGraph chatbot.
3. LangGraph maintains conversation state and manages message history.
4. The Groq LLM processes the user's query.
5. If external information is required, the LLM selects the appropriate tool.
6. LangGraph's `ToolNode` executes the selected tool.
7. The retrieved information is passed back to the LLM.
8. The LLM generates a final response and Streamlit displays it.

## 🏗️ System Architecture

![LangGraph Chatbot Workflow](assets/architecture.png)

## ⚠️ Important Notes

- Google News RSS results may not always be real-time.
- Weather data depends on Open-Meteo API availability.
- Wikipedia information should be independently verified for high-stakes topics.
- Groq API usage is subject to its rate limits and token quotas.
- LangGraph `InMemorySaver` stores checkpoint data in memory; conversation state is lost when the application process restarts.

## 📌 Future Improvements

- Long-term conversational memory. Now it is add in project [Done]
- Multiple LLM providers and model selection.
- Improved agent routing and tool orchestration.
- Persistent conversation storage. Also this added [Done]
- Better error handling and token optimization.
- Deployment with Docker and cloud hosting.

## 👨‍💻 Author

**Suryansh Kumar Pathak**

- GitHub: [Suryansh2301](https://github.com/Suryansh2301)

---