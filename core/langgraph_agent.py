"""
LangGraph Agent for Enterprise Support

This module implements the main agent using LangGraph for state management
and workflow orchestration with LangChain tools.
"""

import sys
import os
import re
from typing import TypedDict, Annotated, Sequence, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.langchain_tools import get_tools
from core.templates import get_system_instruction
from core.validation import validate_refund_response

load_dotenv()


class LangGraphSupportAgent:
    """
    Enterprise Support Agent using LangGraph for workflow orchestration.
    
    Features:
    - State management with LangGraph
    - Tool calling with LangChain
    - Automatic validation of responses
    - Session-based memory
    - LangSmith tracing (automatic)
    """
    
    def __init__(self, model_name: str = "llama-3.3-70b-versatile"):
        """
        Initialize the LangGraph support agent.
        
        Args:
            model_name: Groq model to use
        """
        # Initialize LLM
        self.llm = ChatGroq(
            model=model_name,
            temperature=0,
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        
        # Get tools
        self.tools = get_tools()
        
        # Create system message
        system_message = get_system_instruction("default")
        
        # Create agent using prebuilt react agent
        self.agent = create_react_agent(
            self.llm,
            self.tools,
            prompt=system_message  # System prompt as string
        )
        
        # Session storage for order context
        self.session_order_context = {}
        
        print("✅ LangGraph Support Agent initialized")
    
    def _extract_order_id(self, text: str) -> Optional[str]:
        """Extract order ID from text."""
        match = re.search(r"ORD-\d+", text)
        return match.group(0) if match else None
    
    async def chat(self, session_id: str, message: str) -> str:
        """
        Process a user message and return the agent's response.
        
        Args:
            session_id: Unique session identifier
            message: User's message
            
        Returns:
            Agent's response
        """
        # Extract order ID for validation context
        order_id = self._extract_order_id(message)
        if order_id:
            from tools.order_tools import get_order_details
            order = get_order_details(order_id)
            if order:
                self.session_order_context[session_id] = {
                    "order_id": order_id,
                    "total_amount": order.total_amount
                }
        
        # Create config with thread_id for memory
        config = {"configurable": {"thread_id": session_id}}
        
        # Invoke agent
        result = await self.agent.ainvoke(
            {"messages": [HumanMessage(content=message)]},
            config=config
        )
        
        # Extract response
        messages = result.get("messages", [])
        response = ""
        for msg in reversed(messages):
            if isinstance(msg, AIMessage):
                response = msg.content
                break
        
        if not response:
            return "I apologize, but I couldn't process your request. Please try again."
        
        # Apply validation
        order_total = None
        if session_id in self.session_order_context:
            order_total = self.session_order_context[session_id].get("total_amount")
        
        validated_response = validate_refund_response(response, order_total)
        
        return validated_response


# Global agent instance
_agent_instance = None


def get_agent() -> LangGraphSupportAgent:
    """Get or create the global agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = LangGraphSupportAgent()
    return _agent_instance


async def chat_with_agent(session_id: str, message: str) -> str:
    """
    Main entry point for chatting with the agent.
    
    Args:
        session_id: Unique session identifier
        message: User's message
        
    Returns:
        Agent's response
    """
    agent = get_agent()
    return await agent.chat(session_id, message)


# For backward compatibility
async def main():
    """Test the agent."""
    print("\n" + "="*70)
    print("LANGGRAPH SUPPORT AGENT TEST")
    print("="*70)
    
    agent = get_agent()
    
    # Test 1: Order lookup
    print("\n👤 User: Check order ORD-001")
    response = await agent.chat("test_session_1", "Check order ORD-001")
    print(f"🤖 Agent: {response}")
    
    # Test 2: Follow-up question
    print("\n👤 User: What is the status?")
    response = await agent.chat("test_session_1", "What is the status?")
    print(f"🤖 Agent: {response}")
    
    print("\n" + "="*70)
    print("Test complete!")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
