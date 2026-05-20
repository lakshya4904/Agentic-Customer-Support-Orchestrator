# 🚀 Getting Started Guide - Enterprise Support Agent

## Quick Start (5 Minutes)

Follow these steps to get your Enterprise Support Agent up and running.

---

## Prerequisites

Before starting, ensure you have:
- ✅ Python 3.10 or higher installed
- ✅ Virtual environment created (`.venv` folder exists)
- ✅ Groq API key (for LLM access)

---

## Step 1: Activate Virtual Environment

### Windows (PowerShell)
```powershell
.\.venv\Scripts\Activate.ps1
```

### Windows (Command Prompt)
```cmd
.venv\Scripts\activate.bat
```

### Linux/Mac
```bash
source .venv/bin/activate
```

**Verify activation**: Your prompt should show `(.venv)` at the beginning.

---

## Step 2: Install/Update Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# Or if using uv (faster)
uv pip install -r requirements.txt
```

**Key dependencies installed:**
- `pydantic-ai` - Agent framework
- `chromadb` - Vector database
- `groq` - LLM API
- `fastapi` - API framework
- `pytest` - Testing framework

---

## Step 3: Configure Environment Variables

### Check if .env file exists
```bash
# Windows
type .env

# Linux/Mac
cat .env
```

### Required environment variables in `.env`:
```env
# Groq API Key (Required)
GROQ_API_KEY=your_groq_api_key_here

# Database Configuration
DATABASE_PATH=data/database/database.db

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/query_engine.log

# Model Configuration
MODEL_NAME=groq:llama-3.3-70b-versatile
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

### Get Groq API Key (if you don't have one):
1. Go to https://console.groq.com/
2. Sign up for free account
3. Navigate to API Keys section
4. Create new API key
5. Copy and paste into `.env` file

---

## Step 4: Initialize the Database

### Option A: Use Existing In-Memory Data (Quick Start)
The system comes with 6 sample orders in `tools/order_tools.py`. You can use these directly.

```bash
# Test that order tools work
python tools/order_tools.py
```

**Expected output:**
```
Testing get_order_status:
ORD-001 status: Delivered
ORD-002 status: Shipped
...
```

### Option B: Migrate to SQLite Database (Recommended for Production)
```bash
# Run migration script
python scripts/migrate_orders_to_sqlite.py

# Verify migration
python scripts/migrate_orders_to_sqlite.py --verify-only
```

**Expected output:**
```
======================================================================
ORDER MIGRATION: In-Memory → SQLite
======================================================================
✅ Successfully migrated: 6 orders
```

---

## Step 5: Initialize Knowledge Base (RAG System)

### Check if knowledge base exists
```bash
# Windows
dir database\knowledge_base

# Linux/Mac
ls -la database/knowledge_base
```

### If knowledge base doesn't exist, create it:
```bash
# Run the ingestor to populate ChromaDB
python core/ingestor.py
```

**This will:**
- Load documents from your data source
- Create embeddings
- Store in ChromaDB vector database

---

## Step 6: Test the Agent

### Option 1: Interactive Console Test
```bash
python core/support_agent.py
```

**What happens:**
- Runs predefined test scenarios
- Shows agent responses
- Demonstrates session management
- Tests order lookup and policy queries

**Expected output:**
```
User_123: Hi
[Agent response...]

User_123: Check order ORD-001
Order ID: ORD-001
Customer ID: CUST-101
Product: Laptop Pro 15
...
```

### Option 2: Custom Interactive Test

Create a test script `test_agent.py`:
```python
import asyncio
from core.support_agent import chat_with_agent

async def test():
    session_id = "my_test_session"
    
    # Test 1: Greeting
    response = await chat_with_agent(session_id, "Hello!")
    print(f"Agent: {response}\n")
    
    # Test 2: Check order
    response = await chat_with_agent(session_id, "Check order ORD-001")
    print(f"Agent: {response}\n")
    
    # Test 3: Follow-up question
    response = await chat_with_agent(session_id, "What is the status?")
    print(f"Agent: {response}\n")
    
    # Test 4: Policy query
    response = await chat_with_agent(session_id, "What is your refund policy?")
    print(f"Agent: {response}\n")

if __name__ == "__main__":
    asyncio.run(test())
```

Run it:
```bash
python test_agent.py
```

---

## Step 7: Run Tests (Optional but Recommended)

### Run all unit tests
```bash
pytest core/ tools/ -v
```

### Run integration tests
```bash
pytest tests/integration/ -v
```

### Run specific test file
```bash
python tests/integration/test_order_flow.py
```

**Expected result:** All tests should pass ✅

---

## Step 8: Start the API Server (Optional)

If you want to expose the agent via REST API:

```bash
# Start FastAPI server
python api/main.py
```

**Or using uvicorn:**
```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**Access the API:**
- API endpoint: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

**Test the API:**
```bash
# Using curl
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is your refund policy?"}'

# Using Python requests
python -c "import requests; print(requests.post('http://localhost:8000/query', json={'query': 'Check order ORD-001'}).json())"
```

---

## Common Usage Scenarios

### Scenario 1: Check an Order
```python
import asyncio
from core.support_agent import chat_with_agent

async def check_order():
    response = await chat_with_agent("user_123", "Check order ORD-001")
    print(response)

asyncio.run(check_order())
```

### Scenario 2: Query Policy
```python
import asyncio
from core.support_agent import chat_with_agent

async def query_policy():
    response = await chat_with_agent("user_456", "What is your refund policy?")
    print(response)

asyncio.run(query_policy())
```

### Scenario 3: Multi-turn Conversation
```python
import asyncio
from core.support_agent import chat_with_agent

async def conversation():
    session = "user_789"
    
    # Turn 1
    r1 = await chat_with_agent(session, "Check order ORD-002")
    print(f"Turn 1: {r1}\n")
    
    # Turn 2 (uses context from Turn 1)
    r2 = await chat_with_agent(session, "Can I return it?")
    print(f"Turn 2: {r2}\n")
    
    # Turn 3 (still has context)
    r3 = await chat_with_agent(session, "How long will the refund take?")
    print(f"Turn 3: {r3}\n")

asyncio.run(conversation())
```

---

## Troubleshooting

### Issue 1: Import Error with mistralai
```
ImportError: cannot import name 'Mistral' from 'mistralai'
```

**Solution:** This is a known compatibility issue. It doesn't affect functionality. To suppress:
```bash
pip uninstall mistralai
pip install mistralai==0.4.2
```

Or ignore it - the system works fine without it.

### Issue 2: Groq API Key Error
```
Error: GROQ_API_KEY not found
```

**Solution:**
1. Check `.env` file exists
2. Verify `GROQ_API_KEY=your_key_here` is set
3. Restart terminal/reload environment

### Issue 3: ChromaDB Not Found
```
Error: Collection not found
```

**Solution:**
```bash
# Initialize the knowledge base
python core/ingestor.py
```

### Issue 4: Database Not Found
```
Error: database.db not found
```

**Solution:**
```bash
# Run migration to create database
python scripts/migrate_orders_to_sqlite.py
```

### Issue 5: Module Not Found
```
ModuleNotFoundError: No module named 'pydantic_ai'
```

**Solution:**
```bash
# Ensure virtual environment is activated
.\.venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

---

## Project Structure Overview

```
📦 Enterprise Support Agent
├── 📁 core/                    # Core system modules
│   ├── support_agent.py        # Main agent (START HERE)
│   ├── query_engine.py         # Hybrid RAG system
│   ├── validation.py           # Safety guardrails
│   ├── templates.py            # Prompt templates
│   └── config.py               # Configuration
├── 📁 tools/                   # Agent tools
│   ├── order_tools.py          # Order management
│   ├── db_tools.py             # Database operations
│   └── rag_tools.py            # RAG operations
├── 📁 data/                    # Data storage
│   └── database/               # SQLite database
├── 📁 database/                # ChromaDB vector store
│   └── knowledge_base/
├── 📁 tests/                   # Test suites
│   └── integration/            # Integration tests
├── 📁 scripts/                 # Utility scripts
│   └── migrate_orders_to_sqlite.py
├── 📁 api/                     # REST API
│   └── main.py                 # FastAPI app
├── .env                        # Environment variables
└── requirements.txt            # Dependencies
```

---

## Quick Reference Commands

```bash
# Activate environment
.\.venv\Scripts\Activate.ps1

# Test agent
python core/support_agent.py

# Run tests
pytest -v

# Run integration tests
pytest tests/integration/ -v

# Migrate data
python scripts/migrate_orders_to_sqlite.py

# Start API server
python api/main.py

# Check order tools
python tools/order_tools.py

# Initialize knowledge base
python core/ingestor.py
```

---

## Next Steps

After getting started:

1. **Customize the agent** - Edit `core/templates.py` for custom prompts
2. **Add your data** - Populate database with real orders
3. **Add knowledge** - Ingest your company policies into RAG system
4. **Deploy** - See `NEXT_STEPS.md` for production deployment
5. **Monitor** - Check logs in `logs/` directory

---

## Getting Help

- **Documentation**: See `COMPLETION_SUMMARY.md` for overview
- **Detailed docs**: See `TASKS_COMPLETION_FINAL.md`
- **Deployment**: See `NEXT_STEPS.md`
- **Tests**: See `tests/integration/README.md`

---

## Success Checklist

- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] `.env` file configured with Groq API key
- [ ] Database initialized (migration run)
- [ ] Knowledge base populated (ingestor run)
- [ ] Agent tested successfully
- [ ] Tests passing

**Once all checked, you're ready to go! 🚀**

---

**Need help?** Check the troubleshooting section above or review the documentation files.
