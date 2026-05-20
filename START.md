# 🚀 Start Here - Quick Guide

## Get Started in 3 Steps

### 1. Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Set Your API Key
Edit `.env` file and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

Get a free API key at: https://console.groq.com/

### 3. Run the Agent
```powershell
python quick_start.py
```

Then select **option 6** for interactive mode and start chatting!

---

## What Can You Do?

### Try These Commands:
- "Check order ORD-001"
- "What is your refund policy?"
- "Can I return order ORD-002?"

### Available Sample Orders:
- **ORD-001**: Laptop Pro 15 - $1299.99 (Delivered)
- **ORD-002**: Wireless Mouse - $49.98 (Shipped)
- **ORD-003**: USB-C Hub - $79.99 (Processing)
- **ORD-004**: Mechanical Keyboard - $159.99 (Shipped)
- **ORD-005**: Monitor 27 inch - $399.99 (Delivered)
- **ORD-006**: Webcam HD - $89.99 (Processing)

---

## Features

✅ **Order Management** - Look up order status and details  
✅ **Policy Queries** - Search knowledge base using RAG  
✅ **Multi-turn Conversations** - Context-aware chat  
✅ **Safety Guardrails** - Refund validation and security  
✅ **Session Management** - Persistent conversation history  

---

## Troubleshooting

### "GROQ_API_KEY not found"
Make sure `.env` file exists and contains:
```env
GROQ_API_KEY=your_actual_key_here
```

### "Module not found"
Activate virtual environment:
```powershell
.\.venv\Scripts\Activate.ps1
```

### LangSmith SSL Warnings
These warnings are normal and don't affect functionality. You can safely ignore them.

---

## More Information

- **README.md** - Full project documentation
- **GETTING_STARTED.md** - Detailed setup guide
- **quick_start.py** - Interactive demo script

---

## Architecture

```
User Input
    ↓
LangGraph Agent (LangChain)
    ↓
Tools: Order Lookup | Policy Search (RAG) | Database
    ↓
Response with Safety Validation
```

**Framework**: LangChain + LangGraph  
**LLM**: Groq (llama-3.3-70b-versatile)  
**Vector DB**: ChromaDB  
**Database**: SQLite  

---

**That's it! You're ready to go.** 🎉

Run `python quick_start.py` and select option 6 to start chatting!
