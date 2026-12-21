# LangGraph Chatbot 🤖

A simple AI-powered conversational chatbot built using **LangGraph, LangChain, Groq, and Streamlit**. It uses Groq's LLM to generate intelligent responses and LangGraph to manage the conversation flow and message history.

## 🚀 Features

- AI-powered conversational interface.
- Powered by Groq LLM.
- Built using LangGraph for conversation management.
- Maintains conversation history.
- System prompt for structured and clear responses.
- Interactive web interface using Streamlit.
- Fast response generation.

## 🛠️ Tech Stack

- **Python** – Core programming language
- **LangGraph** – Conversation workflow management
- **LangChain** – LLM integration
- **Groq API** – Language model inference
- **Streamlit** – Chatbot user interface

## 📂 Project Structure

```text
LangGraph_ChatBot/
│
├── frontend.py       # Streamlit chatbot interface
├── backend.py        # LangGraph workflow and LLM logic
├── .env              # Groq API key
├── requirements.txt  # Project dependencies
└── README.md         # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Suryansh2301/Agentic_chatbot.git
cd LangGraph_ChatBot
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
3. LangGraph manages the conversation state and message history.
4. The Groq LLM processes the conversation and generates a response.
5. The response is returned and displayed in the Streamlit interface.

## 📌 Future Improvements

- Long-term conversational memory.
- Multiple AI models.
- Document-based RAG integration.
- AI agent and tool-calling capabilities.
- Improved chat interface.

## 👨‍💻 Author

**Suryansh Kumar Pathak**

- GitHub: [Suryansh2301](https://github.com/Suryansh2301)

---
