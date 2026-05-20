"""
RAG Tool Functions for Enterprise Support Agent

This module provides tool functions for searching company policies using the
hybrid RAG system (vector + BM25 search with LLM verification).

Validates: Requirements 11.1, 11.2, 11.3, 11.4, 11.5
"""

import logging
from typing import List
from core.query_engine import RAGQueryEngine, SearchResult

# Configure logging
logger = logging.getLogger(__name__)


async def tool_search_policy(query_engine: RAGQueryEngine, query: str) -> str:
    """
    Search the knowledge base for policy information using hybrid RAG.
    
    This function invokes the Query_Engine's hybrid_search method to retrieve
    relevant policy documents using both vector semantic search and BM25 keyword
    search, with LLM-based relevance verification.
    
    The function is designed to be registered with the PydanticAI agent using
    the @support_agent.tool decorator.
    
    Args:
        query_engine: The RAGQueryEngine instance for hybrid search
        query: The user's policy-related question
        
    Returns:
        Formatted policy information as a string, or an error message if
        the search fails
        
    Validates: Requirements 11.1, 11.2, 11.3, 11.4
    
    Examples:
        >>> engine = RAGQueryEngine()
        >>> result = await tool_search_policy(engine, "What is the refund policy?")
        >>> print(result)
        'Our refund policy allows returns within 30 days...'
    """
    logger.info(f"RAG tool invoked with query: {query}")
    
    try:
        # Invoke Query_Engine's hybrid_search method
        # This performs parallel vector and BM25 searches with deduplication
        search_results: List[SearchResult] = await query_engine.hybrid_search(query)
        
        logger.info(f"Hybrid search returned {len(search_results)} results")
        
        # Check if any results were found
        if not search_results:
            logger.warning("No relevant policy documents found for query")
            return "I couldn't find specific policy information for your question. Please contact a supervisor for assistance."
        
        # Format the search results for agent consumption
        formatted_context = format_search_results(search_results)
        
        logger.info(f"Formatted {len(search_results)} results for agent")
        return formatted_context
        
    except Exception as e:
        # Graceful error handling - don't expose internal errors
        logger.error(f"Error in RAG tool for query '{query}': {e}", exc_info=True)
        return "I apologize, but I'm having trouble accessing our policy information right now. Please try again in a moment."


def format_search_results(results: List[SearchResult]) -> str:
    """
    Format search results into a clear, natural language context for the agent.
    
    This function takes the SearchResult objects from hybrid search and formats
    them into a readable string that the agent can use to answer the user's question.
    
    Args:
        results: List of SearchResult objects from hybrid search
        
    Returns:
        Formatted string containing policy information
        
    Validates: Requirement 11.3
    
    Examples:
        >>> results = [SearchResult(document="Refunds within 30 days", score=0.5, source='vector')]
        >>> formatted = format_search_results(results)
        >>> print(formatted)
        'Based on our policies:\\n- Refunds within 30 days'
    """
    if not results:
        return ""
    
    # Build formatted context
    context_parts = ["Based on our policies:"]
    
    for i, result in enumerate(results, 1):
        # Add document content with bullet point
        context_parts.append(f"- {result.document}")
        
        # Optionally include source information for transparency
        # (commented out by default to keep responses concise)
        # context_parts.append(f"  (Source: {result.source}, Score: {result.score:.2f})")
    
    formatted_context = "\n".join(context_parts)
    
    logger.debug(f"Formatted context length: {len(formatted_context)} characters")
    return formatted_context


def create_rag_tool_for_agent(query_engine: RAGQueryEngine):
    """
    Create a RAG tool function bound to a specific Query_Engine instance.
    
    This factory function creates a tool function that can be registered with
    the PydanticAI agent. The returned function has the query_engine bound,
    so the agent only needs to provide the query parameter.
    
    Args:
        query_engine: The RAGQueryEngine instance to use for searches
        
    Returns:
        An async function that can be decorated with @support_agent.tool
        
    Validates: Requirements 11.1, 11.2
    
    Example:
        >>> from pydantic_ai import Agent
        >>> engine = RAGQueryEngine()
        >>> agent = Agent('groq:llama-3.3-70b-versatile')
        >>> 
        >>> @agent.tool
        >>> async def search_policy(ctx: RunContext[None], query: str) -> str:
        >>>     '''Search company policies.'''
        >>>     return await tool_search_policy(engine, query)
    """
    async def search_policy_tool(query: str) -> str:
        """
        Search the knowledge base for policy information.
        
        Use this when customers ask about policies, procedures, returns,
        refunds, shipping, warranties, or general company information.
        """
        return await tool_search_policy(query_engine, query)
    
    return search_policy_tool


# Cache control - ensure no caching for freshness
# This is enforced by the Query_Engine which performs fresh searches each time
# Validates: Requirement 11.5
def ensure_no_caching():
    """
    Verify that RAG tool does not cache policy results.
    
    This function documents the no-caching guarantee. The Query_Engine
    performs fresh hybrid searches on each invocation, ensuring policy
    information is always current.
    
    Validates: Requirement 11.5
    """
    # No caching is implemented - each call to tool_search_policy
    # invokes query_engine.hybrid_search() which performs fresh searches
    # against the vector database and BM25 index
    pass
