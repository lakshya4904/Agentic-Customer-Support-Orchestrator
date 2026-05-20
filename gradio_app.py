"""
Gradio UI for Agentic Customer Support Orchestrator

Features:
1. Chat interface with the agent
2. Database CRUD operations (orders)
3. Policy management (add/remove/view policies)
4. Real-time updates
5. Comprehensive logging
"""

import gradio as gr
import asyncio
import sys
import os
from datetime import datetime
from typing import List, Optional
import chromadb
import pandas as pd

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.support_agent import chat_with_agent
from data.database.db_manager import DatabaseManager
from tools.order_tools import get_order_details, get_all_orders
from utils.app_logger import create_app_logger

# Initialize logger
app_logger = create_app_logger("gradio_app", log_dir="logs")
logger = app_logger.get_logger()

logger.info("Initializing Gradio application components...")

# Initialize database manager
try:
    db_manager = DatabaseManager("data/database/database.db")
    db_manager.initialize_schema()
    app_logger.log_success("Database manager initialized")
except Exception as e:
    app_logger.log_error(f"Failed to initialize database: {e}")
    raise

# Initialize ChromaDB for policy management
try:
    chroma_client = chromadb.PersistentClient(path="./database/knowledge_base")
    policy_collection = chroma_client.get_or_create_collection(name="tech_knowledge")
    app_logger.log_success("ChromaDB initialized")
except Exception as e:
    app_logger.log_error(f"Failed to initialize ChromaDB: {e}")
    raise


# ============================================================================
# CHAT INTERFACE
# ============================================================================

async def chat_interface_streaming(message: str, history: List, session_id: str):
    """
    Handle chat messages with the agent using streaming responses.
    
    Args:
        message: User's message
        history: Chat history (list of message dicts)
        session_id: Session identifier
        
    Yields:
        Updated history with streaming response
    """
    if not message.strip():
        yield history
        return
    
    try:
        app_logger.log_user_action("Chat Message", f"Session: {session_id} | Message: {message[:50]}...")
        
        # Add user message immediately
        history.append({"role": "user", "content": message})
        yield history
        
        # Get agent response (non-streaming for now, but we'll simulate streaming)
        response = await chat_with_agent(session_id, message)
        
        app_logger.log_agent_response(session_id, message, response)
        
        # Stream the response word by word for better UX
        history.append({"role": "assistant", "content": ""})
        
        words = response.split()
        for i, word in enumerate(words):
            history[-1]["content"] += word + " "
            yield history
            await asyncio.sleep(0.02)  # Small delay for streaming effect
        
        # Final update with complete response
        history[-1]["content"] = response
        yield history
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        app_logger.log_error(f"Chat error for session {session_id}: {e}")
        logger.exception("Full traceback:")
        
        history.append({"role": "assistant", "content": error_msg})
        yield history


def chat_wrapper_streaming(message: str, history: List, session_id: str):
    """Wrapper to run async streaming chat in sync context."""
    async def run():
        async for updated_history in chat_interface_streaming(message, history, session_id):
            yield updated_history
    
    # Create event loop for async generator
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        gen = run()
        while True:
            try:
                yield loop.run_until_complete(gen.__anext__())
            except StopAsyncIteration:
                break
    finally:
        loop.close()


# ============================================================================
# DATABASE CRUD OPERATIONS
# ============================================================================

def get_orders_dataframe():
    """Get all orders as a pandas DataFrame."""
    try:
        orders = db_manager.get_all_orders()
        if orders:
            df = pd.DataFrame(orders)
            return df
        return pd.DataFrame(columns=["order_id", "customer_id", "product_name", "quantity", "status", "order_date", "total_amount"])
    except Exception as e:
        return pd.DataFrame({"Error": [str(e)]})


def create_order(order_id: str, customer_id: str, product_name: str, quantity: int, status: str, total_amount: float):
    """Create a new order."""
    try:
        app_logger.log_user_action("Create Order", f"ID: {order_id}")
        
        if not all([order_id, customer_id, product_name, status]):
            app_logger.log_warning("Create order failed: Missing required fields")
            return "❌ Error: All fields are required", get_orders_dataframe()
        
        if quantity <= 0:
            app_logger.log_warning("Create order failed: Invalid quantity")
            return "❌ Error: Quantity must be greater than 0", get_orders_dataframe()
        
        if total_amount <= 0:
            app_logger.log_warning("Create order failed: Invalid amount")
            return "❌ Error: Total amount must be greater than 0", get_orders_dataframe()
        
        order_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        success = db_manager.insert_order(
            order_id=order_id,
            customer_id=customer_id,
            product_name=product_name,
            quantity=int(quantity),
            status=status,
            order_date=order_date,
            total_amount=float(total_amount)
        )
        
        if success:
            app_logger.log_database_operation("CREATE", f"Order {order_id}", True)
            return f"✅ Order {order_id} created successfully!", get_orders_dataframe()
        else:
            app_logger.log_database_operation("CREATE", f"Order {order_id} (already exists)", False)
            return f"❌ Error: Order {order_id} already exists", get_orders_dataframe()
    except Exception as e:
        app_logger.log_error(f"Create order exception: {e}")
        logger.exception("Full traceback:")
        return f"❌ Error: {str(e)}", get_orders_dataframe()


def update_order(order_id: str, new_status: str):
    """Update order status."""
    try:
        app_logger.log_user_action("Update Order", f"ID: {order_id} → Status: {new_status}")
        
        if not order_id or not new_status:
            app_logger.log_warning("Update order failed: Missing fields")
            return "❌ Error: Order ID and status are required", get_orders_dataframe()
        
        success = db_manager.update_order_status(order_id, new_status)
        
        if success:
            app_logger.log_database_operation("UPDATE", f"Order {order_id} → {new_status}", True)
            return f"✅ Order {order_id} updated to status: {new_status}", get_orders_dataframe()
        else:
            app_logger.log_database_operation("UPDATE", f"Order {order_id} (not found)", False)
            return f"❌ Error: Order {order_id} not found", get_orders_dataframe()
    except Exception as e:
        app_logger.log_error(f"Update order exception: {e}")
        logger.exception("Full traceback:")
        return f"❌ Error: {str(e)}", get_orders_dataframe()


def delete_order(order_id: str):
    """Delete an order."""
    try:
        app_logger.log_user_action("Delete Order", f"ID: {order_id}")
        
        if not order_id:
            app_logger.log_warning("Delete order failed: Missing order ID")
            return "❌ Error: Order ID is required", get_orders_dataframe()
        
        success = db_manager.delete_order(order_id)
        
        if success:
            app_logger.log_database_operation("DELETE", f"Order {order_id}", True)
            return f"✅ Order {order_id} deleted successfully!", get_orders_dataframe()
        else:
            app_logger.log_database_operation("DELETE", f"Order {order_id} (not found)", False)
            return f"❌ Error: Order {order_id} not found", get_orders_dataframe()
    except Exception as e:
        app_logger.log_error(f"Delete order exception: {e}")
        logger.exception("Full traceback:")
        return f"❌ Error: {str(e)}", get_orders_dataframe()


def search_order(order_id: str):
    """Search for a specific order."""
    try:
        if not order_id:
            return "❌ Error: Order ID is required", get_orders_dataframe()
        
        order = db_manager.get_order_by_id(order_id)
        
        if order:
            df = pd.DataFrame([order])
            return f"✅ Order {order_id} found", df
        else:
            return f"❌ Order {order_id} not found", pd.DataFrame()
    except Exception as e:
        return f"❌ Error: {str(e)}", pd.DataFrame()


# ============================================================================
# POLICY MANAGEMENT
# ============================================================================

def get_all_policies():
    """Get all policies from ChromaDB."""
    try:
        result = policy_collection.get()
        
        if result['ids']:
            policies = []
            for i, policy_id in enumerate(result['ids']):
                policies.append({
                    "ID": policy_id,
                    "Content": result['documents'][i],
                    "Metadata": str(result['metadatas'][i]) if result['metadatas'] else "N/A"
                })
            return pd.DataFrame(policies)
        return pd.DataFrame(columns=["ID", "Content", "Metadata"])
    except Exception as e:
        return pd.DataFrame({"Error": [str(e)]})


def add_policy(policy_id: str, policy_content: str, importance: int = 5):
    """Add a new policy to the knowledge base."""
    try:
        app_logger.log_user_action("Add Policy", f"ID: {policy_id}")
        
        if not policy_id or not policy_content:
            app_logger.log_warning("Add policy failed: Missing fields")
            return "❌ Error: Policy ID and content are required", get_all_policies()
        
        # Normalize policy ID
        policy_id = policy_id.lower().replace(" ", "_")
        
        # Add to ChromaDB
        policy_collection.upsert(
            documents=[policy_content],
            metadatas=[{"importance": importance, "added_at": datetime.now().isoformat()}],
            ids=[policy_id]
        )
        
        app_logger.log_policy_operation("ADD", policy_id, True)
        return f"✅ Policy '{policy_id}' added successfully! It will be available in the next query.", get_all_policies()
    except Exception as e:
        app_logger.log_error(f"Add policy exception: {e}")
        logger.exception("Full traceback:")
        return f"❌ Error: {str(e)}", get_all_policies()


def remove_policy(policy_id: str):
    """Remove a policy from the knowledge base."""
    try:
        app_logger.log_user_action("Remove Policy", f"ID: {policy_id}")
        
        if not policy_id:
            app_logger.log_warning("Remove policy failed: Missing policy ID")
            return "❌ Error: Policy ID is required", get_all_policies()
        
        # Normalize policy ID
        policy_id = policy_id.lower().replace(" ", "_")
        
        # Check if exists
        result = policy_collection.get(ids=[policy_id])
        if not result['ids']:
            app_logger.log_policy_operation("REMOVE", f"{policy_id} (not found)", False)
            return f"❌ Error: Policy '{policy_id}' not found", get_all_policies()
        
        # Delete from ChromaDB
        policy_collection.delete(ids=[policy_id])
        
        app_logger.log_policy_operation("REMOVE", policy_id, True)
        return f"✅ Policy '{policy_id}' removed successfully!", get_all_policies()
    except Exception as e:
        app_logger.log_error(f"Remove policy exception: {e}")
        logger.exception("Full traceback:")
        return f"❌ Error: {str(e)}", get_all_policies()


def search_policy(query: str):
    """Search for policies by content."""
    try:
        if not query:
            return "❌ Error: Search query is required", get_all_policies()
        
        # Search in ChromaDB
        results = policy_collection.query(
            query_texts=[query],
            n_results=5
        )
        
        if results['ids'] and results['ids'][0]:
            policies = []
            for i, policy_id in enumerate(results['ids'][0]):
                policies.append({
                    "ID": policy_id,
                    "Content": results['documents'][0][i],
                    "Metadata": str(results['metadatas'][0][i]) if results['metadatas'] else "N/A",
                    "Distance": results['distances'][0][i] if results.get('distances') else "N/A"
                })
            return f"✅ Found {len(policies)} matching policies", pd.DataFrame(policies)
        return "❌ No matching policies found", pd.DataFrame(columns=["ID", "Content", "Metadata"])
    except Exception as e:
        return f"❌ Error: {str(e)}", pd.DataFrame()


def refresh_policies():
    """Refresh the policy list."""
    return "✅ Policies refreshed", get_all_policies()


# ============================================================================
# GRADIO UI
# ============================================================================

def create_ui():
    """Create the Gradio interface."""
    
    with gr.Blocks(title="Agentic Customer Support Orchestrator") as app:
        gr.Markdown("""
        # 🤖 Agentic Customer Support Orchestrator
        
        **Features:**
        - 💬 Chat with AI agent (LangChain/LangGraph)
        - 📦 Manage orders (CRUD operations)
        - 📋 Manage policies (Real-time updates)
        """)
        
        with gr.Tabs():
            # ================================================================
            # TAB 1: CHAT INTERFACE
            # ================================================================
            with gr.Tab("💬 Chat with Agent"):
                gr.Markdown("""
                ### Chat with the AI Support Agent
                
                Try these commands:
                - "Check order ORD-001"
                - "What is your refund policy?"
                - "Can I return order ORD-002?"
                """)
                
                with gr.Row():
                    with gr.Column(scale=3):
                        chatbot = gr.Chatbot(
                            label="Agent Chat",
                            height=500
                        )
                        
                        with gr.Row():
                            msg = gr.Textbox(
                                label="Your Message",
                                placeholder="Type your message here...",
                                scale=4
                            )
                            send_btn = gr.Button("Send", variant="primary", scale=1)
                        
                        clear_btn = gr.Button("Clear Chat")
                    
                    with gr.Column(scale=1):
                        session_id = gr.Textbox(
                            label="Session ID",
                            value="gradio_user_001",
                            info="Change to start a new conversation"
                        )
                        
                        gr.Markdown("""
                        ### 📝 Sample Orders
                        - **ORD-001**: Laptop Pro 15 - $1299.99
                        - **ORD-002**: Wireless Mouse - $49.98
                        - **ORD-003**: USB-C Hub - $79.99
                        - **ORD-004**: Mechanical Keyboard - $159.99
                        - **ORD-005**: Monitor 27 inch - $399.99
                        - **ORD-006**: Webcam HD - $89.99
                        """)
                
                # Chat event handlers with streaming
                msg.submit(chat_wrapper_streaming, [msg, chatbot, session_id], [chatbot]).then(
                    lambda: "", None, msg
                )
                send_btn.click(chat_wrapper_streaming, [msg, chatbot, session_id], [chatbot]).then(
                    lambda: "", None, msg
                )
                clear_btn.click(lambda: [], None, chatbot)
            
            # ================================================================
            # TAB 2: ORDER MANAGEMENT
            # ================================================================
            with gr.Tab("📦 Order Management"):
                gr.Markdown("### Manage Orders (CRUD Operations)")
                
                with gr.Row():
                    refresh_orders_btn = gr.Button("🔄 Refresh Orders", variant="secondary")
                
                orders_table = gr.Dataframe(
                    value=get_orders_dataframe(),
                    label="Orders Database",
                    interactive=False,
                    wrap=True
                )
                
                with gr.Tabs():
                    # CREATE
                    with gr.Tab("➕ Create Order"):
                        with gr.Row():
                            create_order_id = gr.Textbox(label="Order ID", placeholder="ORD-007")
                            create_customer_id = gr.Textbox(label="Customer ID", placeholder="CUST-101")
                        
                        with gr.Row():
                            create_product = gr.Textbox(label="Product Name", placeholder="Product Name")
                            create_quantity = gr.Number(label="Quantity", value=1, minimum=1)
                        
                        with gr.Row():
                            create_status = gr.Dropdown(
                                label="Status",
                                choices=["Processing", "Shipped", "Delivered", "Cancelled"],
                                value="Processing"
                            )
                            create_amount = gr.Number(label="Total Amount ($)", value=0.00, minimum=0)
                        
                        create_btn = gr.Button("Create Order", variant="primary")
                        create_output = gr.Textbox(label="Result", interactive=False)
                    
                    # UPDATE
                    with gr.Tab("✏️ Update Order"):
                        with gr.Row():
                            update_order_id = gr.Textbox(label="Order ID", placeholder="ORD-001")
                            update_status = gr.Dropdown(
                                label="New Status",
                                choices=["Processing", "Shipped", "Delivered", "Cancelled"]
                            )
                        
                        update_btn = gr.Button("Update Status", variant="primary")
                        update_output = gr.Textbox(label="Result", interactive=False)
                    
                    # DELETE
                    with gr.Tab("🗑️ Delete Order"):
                        delete_order_id = gr.Textbox(label="Order ID", placeholder="ORD-001")
                        delete_btn = gr.Button("Delete Order", variant="stop")
                        delete_output = gr.Textbox(label="Result", interactive=False)
                    
                    # SEARCH
                    with gr.Tab("🔍 Search Order"):
                        search_order_id = gr.Textbox(label="Order ID", placeholder="ORD-001")
                        search_btn = gr.Button("Search", variant="primary")
                        search_output = gr.Textbox(label="Result", interactive=False)
                        search_table = gr.Dataframe(label="Search Results", interactive=False)
                
                # Order event handlers
                refresh_orders_btn.click(
                    lambda: get_orders_dataframe(),
                    None,
                    orders_table
                )
                
                create_btn.click(
                    create_order,
                    [create_order_id, create_customer_id, create_product, create_quantity, create_status, create_amount],
                    [create_output, orders_table]
                )
                
                update_btn.click(
                    update_order,
                    [update_order_id, update_status],
                    [update_output, orders_table]
                )
                
                delete_btn.click(
                    delete_order,
                    [delete_order_id],
                    [delete_output, orders_table]
                )
                
                search_btn.click(
                    search_order,
                    [search_order_id],
                    [search_output, search_table]
                )
            
            # ================================================================
            # TAB 3: POLICY MANAGEMENT
            # ================================================================
            with gr.Tab("📋 Policy Management"):
                gr.Markdown("""
                ### Manage Knowledge Base Policies
                
                Add or remove policies in real-time. Changes are immediately available to the agent!
                """)
                
                with gr.Row():
                    refresh_policies_btn = gr.Button("🔄 Refresh Policies", variant="secondary")
                
                policies_table = gr.Dataframe(
                    value=get_all_policies(),
                    label="Policies Knowledge Base",
                    interactive=False,
                    wrap=True
                )
                
                with gr.Tabs():
                    # ADD POLICY
                    with gr.Tab("➕ Add Policy"):
                        add_policy_id = gr.Textbox(
                            label="Policy ID",
                            placeholder="refund_policy",
                            info="Use lowercase with underscores"
                        )
                        add_policy_content = gr.Textbox(
                            label="Policy Content",
                            placeholder="Enter the policy text here...",
                            lines=5
                        )
                        add_policy_importance = gr.Slider(
                            label="Importance",
                            minimum=1,
                            maximum=10,
                            value=5,
                            step=1
                        )
                        add_policy_btn = gr.Button("Add Policy", variant="primary")
                        add_policy_output = gr.Textbox(label="Result", interactive=False)
                        
                        gr.Markdown("""
                        **Example Policies:**
                        - **ID**: `refund_policy` | **Content**: "Refunds are available within 30 days of purchase..."
                        - **ID**: `shipping_policy` | **Content**: "Standard shipping takes 5-7 business days..."
                        - **ID**: `warranty_policy` | **Content**: "All products come with a 1-year warranty..."
                        """)
                    
                    # REMOVE POLICY
                    with gr.Tab("🗑️ Remove Policy"):
                        remove_policy_id = gr.Textbox(
                            label="Policy ID",
                            placeholder="refund_policy"
                        )
                        remove_policy_btn = gr.Button("Remove Policy", variant="stop")
                        remove_policy_output = gr.Textbox(label="Result", interactive=False)
                    
                    # SEARCH POLICY
                    with gr.Tab("🔍 Search Policies"):
                        search_policy_query = gr.Textbox(
                            label="Search Query",
                            placeholder="refund policy"
                        )
                        search_policy_btn = gr.Button("Search", variant="primary")
                        search_policy_output = gr.Textbox(label="Result", interactive=False)
                        search_policy_table = gr.Dataframe(label="Search Results", interactive=False)
                
                # Policy event handlers
                refresh_policies_btn.click(
                    refresh_policies,
                    None,
                    [add_policy_output, policies_table]
                )
                
                add_policy_btn.click(
                    add_policy,
                    [add_policy_id, add_policy_content, add_policy_importance],
                    [add_policy_output, policies_table]
                )
                
                remove_policy_btn.click(
                    remove_policy,
                    [remove_policy_id],
                    [remove_policy_output, policies_table]
                )
                
                search_policy_btn.click(
                    search_policy,
                    [search_policy_query],
                    [search_policy_output, search_policy_table]
                )
            
            # ================================================================
            # TAB 4: SYSTEM INFO
            # ================================================================
            with gr.Tab("ℹ️ System Info"):
                gr.Markdown("""
                ### System Information
                
                **Framework**: LangChain + LangGraph  
                **LLM**: Groq (llama-3.3-70b-versatile)  
                **Vector DB**: ChromaDB  
                **Database**: SQLite  
                
                ### Features
                - ✅ Real-time chat with AI agent
                - ✅ Order CRUD operations
                - ✅ Policy management with instant updates
                - ✅ Session-based conversations
                - ✅ Hybrid RAG (Vector + BM25)
                - ✅ Safety guardrails
                
                ### How It Works
                
                1. **Chat**: Messages are sent to the LangGraph agent which uses LangChain tools
                2. **Orders**: CRUD operations update SQLite database in real-time
                3. **Policies**: Changes to ChromaDB are immediately available to the agent
                
                ### Tips
                - Create orders first, then ask the agent about them
                - Add policies and immediately query them in chat
                - Use different session IDs for separate conversations
                """)
        
        gr.Markdown("""
        ---
        **Agentic Customer Support Orchestrator** | Built with LangChain, LangGraph, and Gradio
        """)
    
    return app


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    app_logger.log_section("GRADIO UI STARTUP")
    
    # Log startup information
    startup_info = {
        "Application": "Agentic Customer Support Orchestrator",
        "Interface": "Gradio Web UI",
        "Database Path": db_manager.db_path,
        "Orders in DB": len(db_manager.get_all_orders()),
        "Policies in KB": policy_collection.count(),
        "Server": "0.0.0.0:7860"
    }
    app_logger.log_startup_info(startup_info)
    
    logger.info("")
    app_logger.log_info("Creating Gradio interface...")
    
    try:
        app = create_ui()
        app_logger.log_success("Gradio interface created")
        
        app_logger.log_section("LAUNCHING WEB SERVER")
        logger.info("Starting Gradio server on http://0.0.0.0:7860")
        logger.info("Press Ctrl+C to stop the server")
        logger.info("")
        
        app.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            show_error=True,
            theme=gr.themes.Soft()
        )
    except KeyboardInterrupt:
        logger.info("\nReceived shutdown signal")
        app_logger.log_shutdown()
    except Exception as e:
        app_logger.log_error(f"Fatal error: {e}")
        logger.exception("Full traceback:")
        app_logger.log_shutdown()
        raise
