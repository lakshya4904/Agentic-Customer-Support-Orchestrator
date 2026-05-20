# 🎨 Gradio UI Guide

## Quick Start

### 1. Install Gradio (if not already installed)
```powershell
pip install gradio pandas
```

### 2. Run the Gradio UI
```powershell
python gradio_app.py
```

### 3. Open in Browser
The UI will automatically open at: **http://localhost:7860**

---

## Features

### 💬 Chat with Agent
- **Real-time chat** with the LangChain/LangGraph agent
- **Session management** - Change session ID to start new conversations
- **Context-aware** - Agent remembers previous messages in the session
- **Sample orders** provided for quick testing

**Try these commands:**
- "Check order ORD-001"
- "What is your refund policy?"
- "Can I return order ORD-002?"
- "What is the status of my order?"

---

### 📦 Order Management (CRUD)

#### ➕ Create Order
- Add new orders to the SQLite database
- All fields required: Order ID, Customer ID, Product, Quantity, Status, Amount
- Order date is automatically set to current time
- **Real-time update** - New orders are immediately available to the agent

**Example:**
- Order ID: `ORD-007`
- Customer ID: `CUST-102`
- Product: `Gaming Mouse`
- Quantity: `2`
- Status: `Processing`
- Amount: `89.99`

#### ✏️ Update Order
- Change order status (Processing → Shipped → Delivered)
- Updates are instant
- Agent will see updated status immediately

#### 🗑️ Delete Order
- Remove orders from database
- Permanent deletion
- Agent will no longer find deleted orders

#### 🔍 Search Order
- Find specific orders by ID
- View detailed information
- Useful for verification before updates/deletes

---

### 📋 Policy Management

#### ➕ Add Policy
- Add new policies to the ChromaDB knowledge base
- **Instant availability** - Agent can use new policies immediately
- Set importance level (1-10) for ranking

**Example Policies:**

**Refund Policy:**
- ID: `refund_policy`
- Content: `Our refund policy allows returns within 30 days of purchase. Items must be in original condition with all packaging. Refunds are processed within 5-7 business days after we receive the returned item. Shipping costs are non-refundable unless the item was defective.`
- Importance: `8`

**Shipping Policy:**
- ID: `shipping_policy`
- Content: `Standard shipping takes 5-7 business days. Express shipping (2-3 days) is available for an additional fee. Free shipping on orders over $100. International shipping available to select countries.`
- Importance: `7`

**Warranty Policy:**
- ID: `warranty_policy`
- Content: `All products come with a 1-year manufacturer warranty covering defects in materials and workmanship. Extended warranties available for purchase. Warranty does not cover accidental damage or normal wear and tear.`
- Importance: `6`

**Return Process:**
- ID: `return_process`
- Content: `To initiate a return: 1) Contact customer support with your order number, 2) Receive return authorization and shipping label, 3) Pack item securely in original packaging, 4) Ship within 14 days of authorization. Refund processed upon inspection.`
- Importance: `8`

#### 🗑️ Remove Policy
- Delete policies from knowledge base
- **Instant removal** - Agent will no longer reference removed policies
- Use exact policy ID (case-insensitive)

#### 🔍 Search Policies
- Search policies by content using vector similarity
- Returns top 5 matching policies
- Shows relevance distance
- Useful for finding existing policies before adding duplicates

---

## Workflow Examples

### Example 1: Add Order and Query It

1. **Go to "Order Management" tab**
2. **Create a new order:**
   - Order ID: `ORD-007`
   - Customer ID: `CUST-103`
   - Product: `Wireless Headphones`
   - Quantity: `1`
   - Status: `Processing`
   - Amount: `149.99`
3. **Click "Create Order"**
4. **Go to "Chat with Agent" tab**
5. **Ask:** "Check order ORD-007"
6. **Agent responds** with the order details you just created!

---

### Example 2: Add Policy and Query It

1. **Go to "Policy Management" tab**
2. **Add a new policy:**
   - ID: `exchange_policy`
   - Content: `Exchanges are available within 30 days. Items must be unused and in original packaging. Exchange for same or different product of equal or greater value. Price difference must be paid for upgrades.`
   - Importance: `7`
3. **Click "Add Policy"**
4. **Go to "Chat with Agent" tab**
5. **Ask:** "What is your exchange policy?"
6. **Agent responds** with the policy you just added!

---

### Example 3: Update Order Status and Verify

1. **Go to "Order Management" tab**
2. **Update an order:**
   - Order ID: `ORD-002`
   - New Status: `Delivered`
3. **Click "Update Status"**
4. **Go to "Chat with Agent" tab**
5. **Ask:** "What is the status of order ORD-002?"
6. **Agent responds** with "Delivered" status!

---

### Example 4: Multi-turn Conversation

1. **Go to "Chat with Agent" tab**
2. **Message 1:** "Check order ORD-001"
   - Agent shows order details
3. **Message 2:** "Can I return it?"
   - Agent provides return policy (uses context from message 1)
4. **Message 3:** "How long will the refund take?"
   - Agent provides refund timeline (still has context)

---

## Tips & Best Practices

### Chat Interface
- ✅ Use descriptive session IDs (e.g., `customer_john_001`)
- ✅ Change session ID to start fresh conversation
- ✅ Clear chat to remove visual clutter (doesn't affect session memory)
- ✅ Test with sample orders first (ORD-001 through ORD-006)

### Order Management
- ✅ Use consistent order ID format (e.g., `ORD-XXX`)
- ✅ Refresh orders table after operations to see changes
- ✅ Search before deleting to verify order exists
- ✅ Use realistic product names and amounts

### Policy Management
- ✅ Use descriptive policy IDs (e.g., `refund_policy`, not `policy1`)
- ✅ Write clear, detailed policy content
- ✅ Set appropriate importance levels (8-10 for critical policies)
- ✅ Search before adding to avoid duplicates
- ✅ Test policies immediately in chat after adding

---

## Troubleshooting

### UI doesn't start
```powershell
# Install missing dependencies
pip install gradio pandas

# Check if port 7860 is available
# If not, edit gradio_app.py and change server_port
```

### Agent not responding
```powershell
# Check if GROQ_API_KEY is set in .env
type .env

# Verify agent works in CLI
python quick_start.py
```

### Orders not showing
```powershell
# Check database exists
dir data\database\database.db

# Run migration if needed
python scripts\migrate_orders_to_sqlite.py
```

### Policies not working
```powershell
# Check ChromaDB directory
dir database\knowledge_base

# Verify collection exists
python -c "import chromadb; client = chromadb.PersistentClient(path='./database/knowledge_base'); print(client.list_collections())"
```

### Changes not reflected in chat
- **Orders**: Changes are instant - try refreshing the orders table
- **Policies**: Changes are instant - the agent queries ChromaDB in real-time
- **Session**: Make sure you're using the same session ID

---

## Advanced Features

### Custom Session IDs
Use meaningful session IDs to track different conversations:
- `customer_john_20260520`
- `support_ticket_12345`
- `demo_session_001`

### Bulk Operations
For bulk order/policy operations, use the Python API directly:
```python
from data.database.db_manager import DatabaseManager

db = DatabaseManager("data/database/database.db")
# Bulk operations here
```

### Export Data
Export orders to CSV:
```python
import pandas as pd
from data.database.db_manager import DatabaseManager

db = DatabaseManager("data/database/database.db")
orders = db.get_all_orders()
df = pd.DataFrame(orders)
df.to_csv("orders_export.csv", index=False)
```

---

## Architecture

```
Gradio UI (Port 7860)
    ↓
┌─────────────────────────────────────┐
│  Chat Tab                           │
│  ├─ chat_with_agent()              │
│  └─ LangGraph Agent                │
│      └─ LangChain Tools            │
├─────────────────────────────────────┤
│  Order Management Tab               │
│  ├─ DatabaseManager                │
│  └─ SQLite (data/database/)        │
├─────────────────────────────────────┤
│  Policy Management Tab              │
│  ├─ ChromaDB Client                │
│  └─ Vector Store (database/kb/)    │
└─────────────────────────────────────┘
```

---

## Keyboard Shortcuts

- **Enter** - Send message in chat
- **Ctrl+Enter** - New line in text input
- **Esc** - Clear current input

---

## Security Notes

- 🔒 Database uses parameterized queries (SQL injection safe)
- 🔒 Agent has safety guardrails (refund validation)
- 🔒 Policy IDs are normalized (lowercase, underscores)
- 🔒 All inputs are validated before processing

---

## Performance

- **Chat response time**: 2-5 seconds (depends on LLM API)
- **Database operations**: < 100ms
- **Policy operations**: < 200ms
- **Concurrent users**: Supports multiple simultaneous users

---

## Next Steps

1. **Customize the UI** - Edit `gradio_app.py` to add features
2. **Add more policies** - Build comprehensive knowledge base
3. **Import real data** - Load actual orders from your system
4. **Deploy** - Host on Hugging Face Spaces or your server

---

## Resources

- **Gradio Docs**: https://gradio.app/docs/
- **LangChain Docs**: https://python.langchain.com/
- **ChromaDB Docs**: https://docs.trychroma.com/

---

**Enjoy your Gradio UI!** 🎉

For questions or issues, check the main README.md or GETTING_STARTED.md files.
