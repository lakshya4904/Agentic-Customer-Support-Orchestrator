"""
LangChain Tools for Enterprise Support Agent

This module defines all tools available to the LangChain agent.
Tools are decorated with @tool for automatic schema generation.
"""

import sys
import os
from typing import Optional
from langchain.tools import tool

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.order_tools import get_order_details, get_order_status, Order
from core.query_engine import RAGQueryEngine


# Initialize RAG engine (singleton)
_rag_engine = None

def get_rag_engine():
    """Get or create RAG engine singleton."""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGQueryEngine()
    return _rag_engine


@tool
def get_order_details_tool(order_id: str) -> str:
    """
    Get complete order details by order ID.
    
    Use this tool when the customer asks about a specific order.
    Provides: order ID, customer ID, product name, quantity, status, order date, and total amount.
    
    Args:
        order_id: The order ID (format: ORD-XXX)
        
    Returns:
        Formatted order details or "Order not found" message
        
    Example:
        Input: "ORD-001"
        Output: "Order ID: ORD-001\\nCustomer ID: CUST-101\\n..."
    """
    try:
        order = get_order_details(order_id)
        if order:
            return (
                f"Order ID: {order.order_id}\n"
                f"Customer ID: {order.customer_id}\n"
                f"Product: {order.product_name}\n"
                f"Quantity: {order.quantity}\n"
                f"Status: {order.status}\n"
                f"Order Date: {order.order_date.strftime('%Y-%m-%d %H:%M')}\n"
                f"Total Amount: ${order.total_amount:.2f}"
            )
        return f"Order {order_id} not found. Please verify the order ID."
    except Exception as e:
        return f"Error retrieving order details: {str(e)}"


@tool
def get_order_status_tool(order_id: str) -> str:
    """
    Get the current status of an order.
    
    Use this tool when the customer only asks about order status.
    Returns: Delivered, Shipped, Processing, or "Order not found"
    
    Args:
        order_id: The order ID (format: ORD-XXX)
        
    Returns:
        Order status or "Order not found" message
        
    Example:
        Input: "ORD-001"
        Output: "Delivered"
    """
    try:
        status = get_order_status(order_id)
        return status
    except Exception as e:
        return f"Error retrieving order status: {str(e)}"


@tool
async def search_policy_tool(query: str) -> str:
    """
    Search the knowledge base for policy information.
    
    Use this tool when the customer asks about:
    - Refund policy
    - Return policy
    - Shipping policy
    - Warranty information
    - General company policies
    
    This tool uses hybrid search (vector + keyword) with LLM verification
    to find the most relevant policy information.
    
    Args:
        query: The customer's question about policies
        
    Returns:
        Relevant policy information or message if no information found
        
    Example:
        Input: "What is your refund policy?"
        Output: "Based on our policies:\\n- Refunds are available within 30 days..."
    """
    try:
        engine = get_rag_engine()
        
        # Perform hybrid search with relevance verification
        results = await engine.hybrid_search(query)
        
        if not results:
            return (
                "I apologize, but I couldn't find specific information about that in our knowledge base. "
                "Please contact our support team for more details."
            )
        
        # Format results
        context_parts = ["Based on our policies:"]
        for result in results[:3]:  # Top 3 results
            context_parts.append(f"- {result.document}")
        
        return "\n".join(context_parts)
        
    except Exception as e:
        return f"I apologize, but I'm having trouble accessing our policy information right now. Error: {str(e)}"


# List of all tools for agent initialization
ALL_TOOLS = [
    get_order_details_tool,
    get_order_status_tool,
    search_policy_tool,
]


def get_tools():
    """Get all available tools for the agent."""
    return ALL_TOOLS


if __name__ == "__main__":
    # Test tools
    print("Testing LangChain Tools")
    print("=" * 70)
    
    # Test order details
    print("\n1. Testing get_order_details_tool:")
    result = get_order_details_tool.invoke({"order_id": "ORD-001"})
    print(result)
    
    # Test order status
    print("\n2. Testing get_order_status_tool:")
    result = get_order_status_tool.invoke({"order_id": "ORD-002"})
    print(result)
    
    print("\n" + "=" * 70)
    print("Tool tests complete!")
