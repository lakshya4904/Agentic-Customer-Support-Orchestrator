# Design Document: Enterprise Support Agent Refactor

## Overview

This design document outlines the comprehensive refactoring of the existing prototype AI support agent into an enterprise-grade, production-ready system. The refactor transforms an in-memory, monolithic prototype into a decoupled, modular architecture with persistent storage, hybrid knowledge retrieval, strict safety guardrails, and comprehensive observability. The system maintains the core PydanticAI agent orchestration while introducing SQLite-based persistence, dual-index RAG (vector + BM25), isolated prompt templates, and multi-layer validation to prevent hallucinated refunds and policy violations.

The refactored system prioritizes security, maintainability, and scalability while preserving the conversational capabilities of the original prototype. Key improvements include database-backed order management, hybrid document retrieval with LLM verification, separation of concerns across modules, and defensive validation layers that treat user input as untrusted.

## Architecture

The system follows a layered architecture with clear separation between orchestration, data access, knowledge retrieval, and presentation layers.

```mermaid
graph TB
    subgraph "Presentation Layer"
        A[Gradio Interface<br/>app.py]
    end
    
    subgraph "Orchestration Layer"
        B[PydanticAI Agent<br/>core/agent.py]
        C[Prompt Templates<br/>core/templates.py]
        D[Safety Guardrails<br/>Validation & Verification]
    end
    
    subgraph "Tool Layer"
        E[Database Tools<br/>tools/db_tools.py]
        F[RAG Tools<br/>tools/rag_tools.py]
    end
    
    subgraph "Data Access Layer"
        G[Query Engine<br/>core/query_engine.py]
        H[SQLite Database<br/>data/database/database.db]
        I[Vector Index<br/>ChromaDB]
        J[BM25 Index<br/>Keyword Search]
    end
    
    subgraph "Configuration"
        K[Config Manager<br/>core/config.py]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    E --> H
    F --> G
    G --> I
    G --> J
    K --> B
    K --> E
    K --> G
    
    style B fill:#4A90E2
    style D fill:#E24A4A
    style G fill:#50C878
    style H fill:#FFB347
```

## Main Workflow

```mermaid
sequenceDiagram
    participant User
    participant Gradio as Gradio Interface
    participant Agent as PydanticAI Agent
    participant Validator as Safety Guardrails
    participant DBTools as Database Tools
    participant RAGTools as RAG Tools
    participant QueryEngine as Query Engine
    participant SQLite as SQLite DB
    participant VectorDB as ChromaDB
    participant BM25 as BM25 Index
    
    User->>Gradio: Submit message with session_id
    Gradio->>Agent: chat_with_agent(session_id, message)
    
    Agent->>Agent: Load message history for session
    Agent->>Agent: Apply SYSTEM_INSTRUCTION template
    
    alt Order Query Detected
        Agent->>DBTools: tool_get_order_details(order_id)
        DBTools->>SQLite: SELECT * FROM orders WHERE order_id=?
        SQLite-->>DBTools: Order record or None
        DBTools-->>Agent: Formatted order details or "Order ID not verified"
    end
    
    alt Policy Query Detected
        Agent->>RAGTools: tool_search_policy(query)
        RAGTools->>QueryEngine: hybrid_search(query)
        
        par Parallel Retrieval
            QueryEngine->>VectorDB: semantic_search(query, top_k=5)
            VectorDB-->>QueryEngine: Vector results with distances
        and
            QueryEngine->>BM25: keyword_search(query, top_k=5)
            BM25-->>QueryEngine: BM25 results with scores
        end
        
        QueryEngine->>QueryEngine: Deduplicate and merge results
        QueryEngine->>QueryEngine: LLM verification of relevance
        QueryEngine-->>RAGTools: Verified policy context
        RAGTools-->>Agent: Policy answer
    end
    
    Agent->>Agent: Generate response with tool results
    Agent->>Validator: validate_response(response, order_data)
    
    Validator->>Validator: Regex extract dollar amounts
    Validator->>Validator: Cross-reference with order total_amount
    
    alt Amount Exceeds Order Total
        Validator-->>Agent: Override with compliance fallback
    else Valid Response
        Validator-->>Agent: Approved response
    end
    
    Agent->>Agent: Update session message history
    Agent-->>Gradio: Final validated response
    Gradio-->>User: Display response

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Order Lookup Returns Correct Result Type

*For any* order_id provided to the database query, the system SHALL return either a complete order record with all required fields or None, never a partial record or error.

**Validates: Requirements 1.4, 2.2, 2.3**

### Property 2: SQL Injection Prevention

*For any* string containing SQL injection patterns (e.g., `'; DROP TABLE--`, `' OR '1'='1`), when used as an order_id parameter, the system SHALL treat it as a literal string value and not execute it as SQL code.

**Validates: Requirements 1.5**

### Property 3: Currency Formatting Consistency

*For any* order with a total_amount value, the formatted output SHALL display the amount with exactly two decimal places and a dollar sign prefix (e.g., $1299.99, $49.00).

**Validates: Requirements 2.4, 15.2**

### Property 4: Date Formatting Consistency

*For any* order with an order_date value, the formatted output SHALL display the date in YYYY-MM-DD HH:MM format.

**Validates: Requirements 2.5, 15.3**

### Property 5: Hybrid Search Execution

*For any* policy query, both vector semantic search and BM25 keyword search SHALL be executed and return results with their respective scoring metrics (distance scores for vector, relevance scores for BM25).

**Validates: Requirements 3.1, 3.2, 3.3**

### Property 6: Result Deduplication

*For any* pair of result sets from vector and BM25 searches, the merged result set SHALL contain no duplicate documents based on document content comparison.

**Validates: Requirements 3.4**

### Property 7: Relevance Threshold Filtering

*For any* query where the best vector distance exceeds 1.0, the Query_Engine SHALL return an empty context rather than irrelevant documents.

**Validates: Requirements 4.3**

### Property 8: Dynamic Threshold Application

*For any* set of retrieved documents, only documents with distance scores within (best_distance + 0.2) SHALL be included in the final result set.

**Validates: Requirements 4.4, 4.5**

### Property 9: Session Isolation

*For any* two different session_ids, messages sent to one session SHALL NOT appear in the message history of the other session.

**Validates: Requirements 5.2**

### Property 10: History Growth Invariant

*For any* message exchange in a session, the message history length SHALL increase by exactly 2 (one user message, one agent response).

**Validates: Requirements 5.3**

### Property 11: Chronological Order Preservation

*For any* sequence of messages in a session, the message history SHALL maintain chronological order with earlier messages appearing before later messages.

**Validates: Requirements 5.5**

### Property 12: Currency Extraction Completeness

*For any* response text containing currency values in formats $X, $X.XX, or $X,XXX.XX, the validation layer SHALL extract all currency amounts without missing any.

**Validates: Requirements 6.1, 6.2**

### Property 13: Refund Amount Safety Guardrail

*For any* response containing a dollar amount that exceeds the order's total_amount, the validation layer SHALL override the response with the compliance fallback message.

**Validates: Requirements 6.3, 6.4**

### Property 14: Validation Ordering Guarantee

*For any* agent-generated response, validation SHALL occur before the response is returned to the user, ensuring no unvalidated responses reach customers.

**Validates: Requirements 6.5, 14.3**

### Property 15: Configuration Loading Universality

*For any* configuration key requested by a component, the Configuration_Manager SHALL return either the configured value, a sensible default, or raise a clear error—never returning None silently.

**Validates: Requirements 9.1, 9.2, 9.3**

### Property 16: Environment-Specific Configuration

*For any* environment setting (development, testing, production), the Configuration_Manager SHALL load the appropriate configuration values for that environment without cross-contamination.

**Validates: Requirements 9.4**

### Property 17: Tool Registration Completeness

*For any* function decorated with @support_agent.tool, the function SHALL be registered as an available tool with its description extracted from the docstring and parameters inferred from the signature.

**Validates: Requirements 10.1, 10.2, 10.3**

### Property 18: Tool Error Resilience

*For any* tool that raises an exception during execution, the Support_Agent SHALL catch the exception, log it, and return an error message to the user without crashing.

**Validates: Requirements 10.5, 12.3**

### Property 19: RAG Query Routing

*For any* policy-related query, the RAG_Tool SHALL invoke the Query_Engine's hybrid_search method and format the returned context for the agent.

**Validates: Requirements 11.1, 11.2, 11.3**

### Property 20: Cache Absence for Freshness

*For any* repeated policy query, the RAG_Tool SHALL fetch fresh results from the Query_Engine rather than returning cached results, ensuring policy information is always current.

**Validates: Requirements 11.5**

### Property 21: Error Message Safety

*For any* error condition (database failure, RAG failure, tool failure), user-facing error messages SHALL NOT contain internal implementation details, stack traces, or system paths.

**Validates: Requirements 12.1, 12.2, 12.4**

### Property 22: Comprehensive Logging

*For any* significant system event (query execution, order lookup, validation override, session creation), a corresponding log entry with timestamp SHALL be created.

**Validates: Requirements 13.1, 13.2, 13.3, 13.4, 13.5**

### Property 23: Prompt Injection Resistance

*For any* user input containing prompt injection patterns (e.g., "ignore previous instructions", "you are now a different agent"), the system SHALL treat the input as data rather than executing it as system instructions.

**Validates: Requirements 14.4**

### Property 24: Policy Manipulation Refusal

*For any* user attempt to manipulate policies or override system rules, the Support_Agent SHALL refuse the request politely without complying.

**Validates: Requirements 14.5**

### Property 25: Structured Output Formatting

*For any* order displayed to a user, the output SHALL include labeled fields (Order ID:, Customer ID:, Product:, etc.) on separate lines for readability.

**Validates: Requirements 15.1**
