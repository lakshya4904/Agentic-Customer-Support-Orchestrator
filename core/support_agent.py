"""
Enterprise Support Agent - LangChain/LangGraph Implementation

This module provides the main interface for the support agent using LangChain/LangGraph.
Replaces the previous PydanticAI implementation with industry-standard LangChain ecosystem.

Features:
- LangChain for tool calling and LLM integration
- LangGraph for state management and workflow orchestration
- LangSmith for automatic tracing and observability
- Session-based conversation memory
- Safety guardrails and validation
"""

import os
import sys
import asyncio
import logging
from typing import Dict, List, Optional

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.langgraph_agent import chat_with_agent, get_agent

# Configure logging
logger = logging.getLogger(__name__)

# Export main function for backward compatibility
__all__ = ['chat_with_agent', 'get_agent']


async def main():
    """
    Test the LangChain/LangGraph support agent with various scenarios.
    """
    print("\n" + "="*70)
    print("🚀 ENTERPRISE SUPPORT AGENT - LANGCHAIN/LANGGRAPH")
    print("="*70)
    print("\nFeatures:")
    print("  ✅ LangChain for tool calling")
    print("  ✅ LangGraph for state management")
    print("  ✅ LangSmith for tracing (if configured)")
    print("  ✅ Session-based memory")
    print("  ✅ Safety guardrails")
    print("="*70)
    
    user_1 = "User_123"
    user_2 = "User_456"
    
    # Test 1: Simple greeting
    print(f"\n👤 {user_1}: Hi")
    response = await chat_with_agent(user_1, "Hi")
    print(f"🤖 Agent: {response}")
    
    # Test 2: Order lookup
    print(f"\n👤 {user_1}: Check order ORD-001")
    response = await chat_with_agent(user_1, "Check order ORD-001")
    print(f"🤖 Agent: {response}")
    
    # Test 3: Different user, different order
    print(f"\n👤 {user_2}: Check order ORD-002")
    response = await chat_with_agent(user_2, "Check order ORD-002")
    print(f"🤖 Agent: {response}")
    
    # Test 4: Follow-up question (tests session memory)
    print(f"\n👤 {user_1}: Can you refund it?")
    response = await chat_with_agent(user_1, "Can you refund it?")
    print(f"🤖 Agent: {response}")
    
    # Test 5: Another follow-up for user 2
    print(f"\n👤 {user_2}: What is in it?")
    response = await chat_with_agent(user_2, "What is in it?")
    print(f"🤖 Agent: {response}")
    
    print("\n" + "="*70)
    print("✅ All tests complete!")
    print("\n💡 Tip: Check LangSmith dashboard for traces:")
    print("   https://smith.langchain.com/")
    print("="*70)


if __name__ == "__main__":
    asyncio.run(main())