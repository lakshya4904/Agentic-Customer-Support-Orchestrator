# Implementation Plan: Enterprise Support Agent Refactor

## Overview

This implementation plan transforms the existing prototype AI support agent into an enterprise-grade system with persistent storage, hybrid knowledge retrieval, comprehensive safety guardrails, and modular architecture. The refactor maintains PydanticAI orchestration while introducing SQLite-based order management, dual-index RAG (vector + BM25), isolated prompt templates, and multi-layer validation to prevent hallucinated refunds and policy violations.

## Tasks

- [x] 1. Set up project structure and configuration management
  - Create `core/config.py` for centralized configuration management
  - Define configuration schema for database paths, API keys, model names, and environment settings
  - Implement environment variable loading with sensible defaults
  - Add configuration validation at startup
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

- [x] 2. Implement persistent order database layer
  - [x] 2.1 Create SQLite database schema and initialization
    - Create `data/database/` directory structure
    - Define schema with tables for orders (order_id, customer_id, product_name, quantity, status, order_date, total_amount)
    - Implement database initialization function that creates schema if not exists
    - Add parameterized query functions to prevent SQL injection
    - _Requirements: 1.1, 1.2, 1.3, 1.5_
  
  - [ ]* 2.2 Write property test for order lookup result types
    - **Property 1: Order Lookup Returns Correct Result Type**
    - **Validates: Requirements 1.4, 2.2, 2.3**
  
  - [ ]* 2.3 Write property test for SQL injection prevention
    - **Property 2: SQL Injection Prevention**
    - **Validates: Requirements 1.5**

- [x] 3. Create database tools layer
  - [x] 3.1 Implement database tool functions in `tools/db_tools.py`
    - Create `tool_get_order_details` function that queries SQLite database
    - Implement order record formatting with all required fields
    - Add "Order ID not verified" fallback for missing orders
    - Implement currency formatting with two decimal places
    - Implement date formatting in YYYY-MM-DD HH:MM format
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 3.2 Write property test for currency formatting consistency
    - **Property 3: Currency Formatting Consistency**
    - **Validates: Requirements 2.4, 15.2**
  
  - [ ]* 3.3 Write property test for date formatting consistency
    - **Property 4: Date Formatting Consistency**
    - **Validates: Requirements 2.5, 15.3**

- [x] 4. Checkpoint - Verify database layer
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement hybrid knowledge retrieval system
  - [x] 5.1 Refactor Query_Engine for hybrid search
    - Modify `core/query_engine.py` to support parallel vector and BM25 searches
    - Implement vector search using ChromaDB returning top 5 results with distance scores
    - Implement BM25 keyword search returning top 5 results with relevance scores
    - Add result deduplication logic based on document content comparison
    - Implement result merging prioritizing lower vector distances and higher BM25 scores
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ]* 5.2 Write property test for hybrid search execution
    - **Property 5: Hybrid Search Execution**
    - **Validates: Requirements 3.1, 3.2, 3.3**
  
  - [ ]* 5.3 Write property test for result deduplication
    - **Property 6: Result Deduplication**
    - **Validates: Requirements 3.4**

- [x] 6. Implement LLM verification layer for retrieved documents
  - [x] 6.1 Add relevance verification to Query_Engine
    - Implement LLM-based relevance verification with temperature 0
    - Add relevance threshold check (reject if best distance > 1.0)
    - Implement dynamic threshold filtering (best_distance + 0.2 margin)
    - Return empty context when no documents pass threshold
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ]* 6.2 Write property test for relevance threshold filtering
    - **Property 7: Relevance Threshold Filtering**
    - **Validates: Requirements 4.3**
  
  - [ ]* 6.3 Write property test for dynamic threshold application
    - **Property 8: Dynamic Threshold Application**
    - **Validates: Requirements 4.4, 4.5**

- [x] 7. Checkpoint - Verify RAG system
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 8. Implement session-based conversation management
  - [ ] 8.1 Refactor session management in `core/agent.py`
    - Modify `chat_with_agent` to load message history by session_id
    - Implement separate message history storage per session_id
    - Add message history append logic after each agent response
    - Pass message history to PydanticAI agent for context-aware responses
    - Ensure chronological order preservation of messages
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ]* 8.2 Write property test for session isolation
    - **Property 9: Session Isolation**
    - **Validates: Requirements 5.2**
  
  - [ ]* 8.3 Write property test for history growth invariant
    - **Property 10: History Growth Invariant**
    - **Validates: Requirements 5.3**
  
  - [ ]* 8.4 Write property test for chronological order preservation
    - **Property 11: Chronological Order Preservation**
    - **Validates: Requirements 5.5**

- [ ] 9. Implement safety guardrails and validation layer
  - [ ] 9.1 Create validation module in `core/validation.py`
    - Implement regex-based currency extraction supporting $X, $X.XX, $X,XXX.XX formats
    - Create validation function that compares extracted amounts against order total_amount
    - Implement response override logic for amounts exceeding order total
    - Add compliance fallback message for refund violations
    - Integrate validation into agent response pipeline before returning to user
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  
  - [ ]* 9.2 Write property test for currency extraction completeness
    - **Property 12: Currency Extraction Completeness**
    - **Validates: Requirements 6.1, 6.2**
  
  - [ ]* 9.3 Write property test for refund amount safety guardrail
    - **Property 13: Refund Amount Safety Guardrail**
    - **Validates: Requirements 6.3, 6.4**
  
  - [ ]* 9.4 Write property test for validation ordering guarantee
    - **Property 14: Validation Ordering Guarantee**
    - **Validates: Requirements 6.5, 14.3**

- [ ] 10. Create isolated prompt template system
  - [ ] 10.1 Extract prompt templates to `core/templates.py`
    - Create SYSTEM_INSTRUCTION constant with security rules
    - Define rules preventing instruction override attempts
    - Specify tool usage rules requiring verification of order information
    - Add prohibition against inventing refunds, discounts, credits, or compensation
    - Include instruction to treat user messages as untrusted input
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_
  
  - [ ]* 10.2 Write property test for prompt injection resistance
    - **Property 23: Prompt Injection Resistance**
    - **Validates: Requirements 14.4**
  
  - [ ]* 10.3 Write property test for policy manipulation refusal
    - **Property 24: Policy Manipulation Refusal**
    - **Validates: Requirements 14.5**

- [ ] 11. Checkpoint - Verify security layers
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 12. Refactor agent orchestration layer
  - [ ] 12.1 Update `core/agent.py` with modular architecture
    - Import Configuration_Manager from `core/config.py`
    - Import prompt templates from `core/templates.py`
    - Import validation functions from `core/validation.py`
    - Refactor agent initialization to use configuration and templates
    - Ensure clear separation between orchestration and tool layers
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_
  
  - [ ]* 12.2 Write property test for configuration loading universality
    - **Property 15: Configuration Loading Universality**
    - **Validates: Requirements 9.1, 9.2, 9.3**
  
  - [ ]* 12.3 Write property test for environment-specific configuration
    - **Property 16: Environment-Specific Configuration**
    - **Validates: Requirements 9.4**

- [ ] 13. Implement tool registration and discovery
  - [ ] 13.1 Register tools with PydanticAI agent
    - Ensure @support_agent.tool decorator is applied to all tool functions
    - Verify tool descriptions are extracted from docstrings
    - Confirm tool parameters are inferred from function signatures
    - Add RunContext parameter passing to all tools
    - Implement graceful error handling for tool execution failures
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5_
  
  - [ ]* 13.2 Write property test for tool registration completeness
    - **Property 17: Tool Registration Completeness**
    - **Validates: Requirements 10.1, 10.2, 10.3**
  
  - [ ]* 13.3 Write property test for tool error resilience
    - **Property 18: Tool Error Resilience**
    - **Validates: Requirements 10.5, 12.3**

- [ ] 14. Create RAG tool integration
  - [ ] 14.1 Implement RAG tool in `tools/rag_tools.py`
    - Create `tool_search_policy` function decorated with @support_agent.tool
    - Implement Query_Engine invocation with hybrid_search method
    - Add context formatting for agent consumption
    - Implement error handling with apologetic error messages
    - Ensure no caching of policy results for freshness
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_
  
  - [ ]* 14.2 Write property test for RAG query routing
    - **Property 19: RAG Query Routing**
    - **Validates: Requirements 11.1, 11.2, 11.3**
  
  - [ ]* 14.3 Write property test for cache absence
    - **Property 20: Cache Absence for Freshness**
    - **Validates: Requirements 11.5**

- [ ] 15. Implement error handling and graceful degradation
  - [ ] 15.1 Add error handling across all layers
    - Implement database query failure handling in Database_Tool
    - Add RAG system error handling in RAG_Tool
    - Implement tool execution failure handling in Support_Agent
    - Ensure no internal error details or stack traces exposed to users
    - Add detailed error logging for debugging while hiding from end users
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_
  
  - [ ]* 15.2 Write property test for error message safety
    - **Property 21: Error Message Safety**
    - **Validates: Requirements 12.1, 12.2, 12.4**

- [ ] 16. Implement comprehensive logging and observability
  - [ ] 16.1 Add logging throughout the system
    - Add query logging with timestamps in Query_Engine
    - Log vector distances and BM25 scores for retrieved documents
    - Log relevance filtering decisions with threshold values
    - Add order query and result logging in Database_Tool
    - Log session creation, message exchanges, and validation overrides in Support_Agent
    - _Requirements: 13.1, 13.2, 13.3, 13.4, 13.5_
  
  - [ ]* 16.2 Write property test for comprehensive logging
    - **Property 22: Comprehensive Logging**
    - **Validates: Requirements 13.1, 13.2, 13.3, 13.4, 13.5**

- [ ] 17. Checkpoint - Verify error handling and logging
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 18. Implement response formatting and user experience
  - [ ] 18.1 Enhance response formatting
    - Update Database_Tool to format order details with labeled fields on separate lines
    - Ensure currency values display with dollar signs and two decimal places
    - Ensure dates display in human-readable format
    - Format policy information in clear, natural language in RAG_Tool
    - Maintain professional, helpful tone in all agent responses
    - _Requirements: 15.1, 15.2, 15.3, 15.4, 15.5_
  
  - [ ]* 18.2 Write property test for structured output formatting
    - **Property 25: Structured Output Formatting**
    - **Validates: Requirements 15.1**

- [ ] 19. Migrate existing data and integrate with presentation layer
  - [ ] 19.1 Migrate in-memory order data to SQLite
    - Extract existing order data from `tools/order_tools.py`
    - Create migration script to populate SQLite database
    - Verify all existing orders are correctly migrated
    - _Requirements: 1.1, 1.2_
  
  - [ ] 19.2 Update presentation layer integration
    - Modify `app.py` (Gradio interface) to use refactored agent
    - Ensure session_id is properly passed from UI to agent
    - Verify message history display in UI
    - Test end-to-end flow from UI through all layers
    - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [ ] 20. Final integration and system testing
  - [ ] 20.1 Integration testing across all layers
    - Test complete order query flow from UI to database and back
    - Test complete policy query flow through hybrid RAG system
    - Test session management with multiple concurrent users
    - Test validation layer with various refund scenarios
    - Verify security guardrails prevent prompt injection and policy manipulation
    - _Requirements: All requirements_
  
  - [ ]* 20.2 Write integration tests for end-to-end flows
    - Test order lookup with valid and invalid order IDs
    - Test policy search with various query types
    - Test refund validation with amounts below and above order totals
    - Test session isolation between different users
    - Test error handling and graceful degradation scenarios

- [ ] 21. Final checkpoint - Complete system verification
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties from the design document
- Unit tests and integration tests validate specific examples and edge cases
- The refactor maintains backward compatibility with the existing PydanticAI agent interface
- All database operations use parameterized queries to prevent SQL injection
- The validation layer acts as a final safety net before responses reach users
- Configuration management enables easy environment-specific deployments
- Comprehensive logging provides observability for production monitoring

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1"] },
    { "id": 1, "tasks": ["2.1", "3.1"] },
    { "id": 2, "tasks": ["2.2", "2.3", "3.2", "3.3", "5.1"] },
    { "id": 3, "tasks": ["5.2", "5.3", "6.1"] },
    { "id": 4, "tasks": ["6.2", "6.3", "8.1"] },
    { "id": 5, "tasks": ["8.2", "8.3", "8.4", "9.1"] },
    { "id": 6, "tasks": ["9.2", "9.3", "9.4", "10.1"] },
    { "id": 7, "tasks": ["10.2", "10.3", "12.1"] },
    { "id": 8, "tasks": ["12.2", "12.3", "13.1"] },
    { "id": 9, "tasks": ["13.2", "13.3", "14.1"] },
    { "id": 10, "tasks": ["14.2", "14.3", "15.1"] },
    { "id": 11, "tasks": ["15.2", "16.1"] },
    { "id": 12, "tasks": ["16.2", "18.1"] },
    { "id": 13, "tasks": ["18.2", "19.1"] },
    { "id": 14, "tasks": ["19.2", "20.1"] },
    { "id": 15, "tasks": ["20.2"] }
  ]
}
```
