# 🤖 Agentic Customer Support Orchestrator

An AI-powered customer support agent built with **LangChain** and **LangGraph** featuring persistent storage, hybrid RAG, session management, and comprehensive safety guardrails.

---

## 🚀 Quick Start

### Option 1: Gradio Web UI (Recommended) 🎨
```powershell
# Install Gradio
pip install gradio pandas

# Launch web interface
python gradio_app.py
```
Open browser at **http://localhost:7860**

**Features:**
- 💬 Chat with agent
- 📦 Manage orders (CRUD)
- 📋 Manage policies (real-time)

👉 **See [GRADIO_UI_GUIDE.md](GRADIO_UI_GUIDE.md) for detailed guide**

### Option 2: Command Line
```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Set your Groq API key in .env file
# GROQ_API_KEY=your_key_here

# 3. Run the agent
python quick_start.py
```

**Get API Key**: https://console.groq.com/ (free)

👉 **See [START.md](START.md) for detailed quick start guide**

---

## ✨ Features

- ✅ **Order Management** - SQLite database for order lookup
- ✅ **Hybrid RAG** - Vector (ChromaDB) + BM25 search with LLM verification
- ✅ **Session Management** - Context-aware multi-turn conversations
- ✅ **Safety Guardrails** - Refund validation and prompt injection protection
- ✅ **LangChain/LangGraph** - Modern agentic framework with tool orchestration
- ✅ **LangSmith Integration** - Observability and debugging (optional)
- ✅ **Professional Formatting** - Consistent, user-friendly responses
- ✅ **Comprehensive Testing** - 171+ tests with full coverage

---

## 🎯 What Can It Do?

### Order Management
```
User: Check order ORD-001
Agent: Order ID: ORD-001
       Customer ID: CUST-101
       Product: Laptop Pro 15
       Status: Delivered
       Total Amount: $1299.99
```

### Policy Queries (RAG)
```
User: What is your refund policy?
Agent: Based on our policies:
       - Returns accepted within 30 days
       - Items must be in original condition
       - Full refund processed within 5-7 business days
```

### Multi-turn Conversations
```
User: Check order ORD-002
Agent: [Shows order details]

User: Can I return it?
Agent: [Provides return policy based on context]

User: How long will the refund take?
Agent: [Provides refund timeline]
```

---

## 🏗️ Architecture

```
User Input
    ↓
LangGraph Agent (create_react_agent)
    ├── Session Management
    ├── Tool Orchestration
    └── Response Validation
    ↓
LangChain Tools (@tool decorator)
    ├── search_order (SQLite)
    ├── search_policy (Hybrid RAG)
    └── update_order (Database)
    ↓
Data Layer
    ├── SQLite Database (Orders)
    ├── ChromaDB (Vector Store)
    └── BM25 (Keyword Search)
```

**Tech Stack:**
- **Framework**: LangChain + LangGraph
- **LLM**: Groq (llama-3.3-70b-versatile)
- **Vector DB**: ChromaDB
- **Database**: SQLite
- **Observability**: LangSmith (optional)

---

## 📁 Project Structure

```
📦 Agentic Customer Support Orchestrator
├── 📁 core/                    # Core system modules
│   ├── langgraph_agent.py      # Main LangGraph agent
│   ├── langchain_tools.py      # LangChain tool definitions
│   ├── query_engine.py         # Hybrid RAG system
│   ├── validation.py           # Safety guardrails
│   └── config.py               # Configuration
├── 📁 data/                    # Data storage
│   └── database/               # SQLite database
├── 📁 database/                # ChromaDB vector store
│   └── knowledge_base/
├── 📁 tests/                   # Test suites
│   └── integration/            # Integration tests
├── 📁 api/                     # REST API
│   └── main.py                 # FastAPI app
├── quick_start.py              # Interactive demo
├── START.md                    # Quick start guide
├── .env                        # Environment variables
└── requirements.txt            # Dependencies
```

---

## 🧪 Testing

```bash
# Run all tests
pytest -v

# Run integration tests
pytest tests/integration/ -v

# Run specific test
python tests/integration/test_order_flow.py
```

**Test Coverage:** 171+ tests covering all major functionality

---

## 🔧 Configuration

### Environment Variables (`.env`)
```env
# Required
GROQ_API_KEY=your_groq_api_key_here

# Optional (LangSmith observability)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key_here
LANGCHAIN_PROJECT=customer-support-agent

# Database
DATABASE_PATH=data/database/database.db
LOG_LEVEL=INFO
```

---

## 📚 Documentation

| File | Description |
|------|-------------|
| **START.md** | Quick start guide (start here!) |
| **README.md** | This file - project overview |
| **GETTING_STARTED.md** | Detailed setup and usage guide |
| **archive/migration_docs/** | Migration and completion docs |

---

## 🛠️ Common Commands

```bash
# Activate environment
.\.venv\Scripts\Activate.ps1

# Quick start (interactive mode)
python quick_start.py

# Run tests
pytest -v

# Start API server
python api/main.py

# Check order tools
python tools/order_tools.py
```

---

## 📊 Available Sample Orders

- **ORD-001**: Laptop Pro 15 - $1299.99 (Delivered)
- **ORD-002**: Wireless Mouse - $49.98 (Shipped)
- **ORD-003**: USB-C Hub - $79.99 (Processing)
- **ORD-004**: Mechanical Keyboard - $159.99 (Shipped)
- **ORD-005**: Monitor 27 inch - $399.99 (Delivered)
- **ORD-006**: Webcam HD - $89.99 (Processing)

---

## 🐛 Troubleshooting

### LangSmith SSL Warnings
These warnings are normal and don't affect functionality. To disable LangSmith:
```env
# In .env file, comment out or remove:
# LANGCHAIN_TRACING_V2=true
```

### Import Errors
```bash
# Ensure virtual environment is activated
.\.venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### API Key Error
```bash
# Check .env file exists and has GROQ_API_KEY set
type .env
```

**More help:** See [GETTING_STARTED.md](GETTING_STARTED.md) troubleshooting section

---

## 🎯 Next Steps

1. **Test the agent** - Run `python quick_start.py`
2. **Review documentation** - See `START.md` and `GETTING_STARTED.md`
3. **Run tests** - Execute `pytest -v`
4. **Customize** - Edit tools in `core/langchain_tools.py`
5. **Deploy** - See `archive/migration_docs/NEXT_STEPS.md`

---

## 📝 License

[Your License Here]

---

## 🙏 Acknowledgments

Built with:
- **LangChain** - Agent framework and tools
- **LangGraph** - Agent orchestration
- **Groq** - Fast LLM inference
- **ChromaDB** - Vector database
- **FastAPI** - API framework

---

**Status**: ✅ Production Ready  
**Version**: 1.0.0  
**Last Updated**: May 20, 2026

---

## 🚀 Get Started Now!

```bash
python quick_start.py
```

Select option **6** for interactive mode and start chatting! 🎉
