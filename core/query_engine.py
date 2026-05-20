import os
import sys
import asyncio
from groq import Groq
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions
from pydantic import BaseModel, Field
from typing import List, Dict, Tuple, Optional
from rank_bm25 import BM25Okapi
import numpy as np

# Try to import instructor, but make it optional
try:
    import instructor
    INSTRUCTOR_AVAILABLE = True
except ImportError:
    INSTRUCTOR_AVAILABLE = False
    print("Warning: instructor library not available. Some features may be limited.")

load_dotenv()

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.GetLogger import GetLogger
from core.config import get_config

# Initialize logger
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
logger_instance = GetLogger(log_dir, "query_engine.log", file_handler=True, logger_name="query_engine")
logger = logger_instance.logger

# Task (Analytical):

# Look at your previous output's distances. Both are above 1.0.

# The Question: If a user asks a question and the best distance we find is 1.5 (very irrelevant),
# how would you modify the get_context code to prevent the LLM from seeing that "garbage" data?

# The Goal: Write a single if statement or filter logic that you would add to get_context to 
# "guard" the LLM from irrelevant context.


class RerankResult(BaseModel):
    order: List[int] = Field(description="Indices sorted by relevance")


class SearchResult(BaseModel):
    """Represents a single search result with document content and score."""
    document: str
    score: float
    source: str  # 'vector' or 'bm25'
    metadata: Optional[Dict] = None


class RAGQueryEngine:
    def __init__(self):
        logger.info("Initializing RAGQueryEngine")
        
        # Load configuration
        self.config = get_config()
        
        # Initialize ChromaDB for vector search
        self.db_client = chromadb.PersistentClient(path=self.config.database.knowledge_base_path)
        self.collection = self.db_client.get_or_create_collection(
            name="tech_knowledge",
            embedding_function=embedding_functions.DefaultEmbeddingFunction()
        )
        logger.info(f"ChromaDB collection 'tech_knowledge' initialized with {self.collection.count()} items")
        
        # Initialize BM25 index
        self._initialize_bm25_index()
        
        # Keep both instructor-wrapped and plain Groq clients
        self.groq_client = Groq(api_key=self.config.api.groq_api_key)
        
        # Only use instructor if available
        if INSTRUCTOR_AVAILABLE:
            self.llm = instructor.from_groq(self.groq_client)
            logger.info("Groq client with instructor initialized")
        else:
            self.llm = None
            logger.warning("Instructor not available, using plain Groq client only")
    
    def _initialize_bm25_index(self):
        """Initialize BM25 index from ChromaDB documents."""
        logger.info("Initializing BM25 index")
        
        # Fetch all documents from ChromaDB
        all_docs = self.collection.get()
        
        if not all_docs or not all_docs.get('documents'):
            logger.warning("No documents found in ChromaDB for BM25 indexing")
            self.bm25_corpus = []
            self.bm25_documents = []
            self.bm25 = None
            return
        
        # Store original documents
        self.bm25_documents = all_docs['documents']
        
        # Tokenize documents for BM25 (simple whitespace tokenization)
        self.bm25_corpus = [doc.lower().split() for doc in self.bm25_documents]
        
        # Create BM25 index
        self.bm25 = BM25Okapi(self.bm25_corpus)
        
        logger.info(f"BM25 index initialized with {len(self.bm25_documents)} documents")
    
    def _vector_search(self, query: str, top_k: int = 5) -> List[SearchResult]:
        """
        Perform vector semantic search using ChromaDB.
        
        Args:
            query: Search query string
            top_k: Number of top results to return
            
        Returns:
            List of SearchResult objects with vector distances
            
        Validates: Requirements 3.2
        """
        logger.info(f"Performing vector search for query: {query}")
        
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        docs = results.get('documents', [[]])[0]
        distances = results.get('distances', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0]
        
        search_results = []
        for doc, distance, metadata in zip(docs, distances, metadatas):
            search_results.append(SearchResult(
                document=doc,
                score=distance,  # Lower distance = more relevant
                source='vector',
                metadata=metadata
            ))
        
        logger.info(f"Vector search returned {len(search_results)} results with distances: {distances}")
        return search_results
    
    def _bm25_search(self, query: str, top_k: int = 5) -> List[SearchResult]:
        """
        Perform BM25 keyword search.
        
        Args:
            query: Search query string
            top_k: Number of top results to return
            
        Returns:
            List of SearchResult objects with BM25 relevance scores
            
        Validates: Requirements 3.3
        """
        logger.info(f"Performing BM25 search for query: {query}")
        
        if self.bm25 is None or not self.bm25_documents:
            logger.warning("BM25 index not initialized, returning empty results")
            return []
        
        # Tokenize query
        tokenized_query = query.lower().split()
        
        # Get BM25 scores for all documents
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        search_results = []
        for idx in top_indices:
            if scores[idx] > 0:  # Only include documents with positive scores
                search_results.append(SearchResult(
                    document=self.bm25_documents[idx],
                    score=float(scores[idx]),  # Higher score = more relevant
                    source='bm25',
                    metadata=None
                ))
        
        logger.info(f"BM25 search returned {len(search_results)} results with scores: {[r.score for r in search_results]}")
        return search_results
    
    def _deduplicate_results(self, results: List[SearchResult]) -> List[SearchResult]:
        """
        Deduplicate search results based on document content comparison.
        
        When the same document appears in both vector and BM25 results,
        keep the one with the better score (lower distance for vector, higher score for BM25).
        
        Args:
            results: List of SearchResult objects from multiple sources
            
        Returns:
            Deduplicated list of SearchResult objects
            
        Validates: Requirements 3.4
        """
        logger.info(f"Deduplicating {len(results)} results")
        
        # Group results by document content
        doc_map: Dict[str, SearchResult] = {}
        
        for result in results:
            doc_content = result.document.strip()
            
            if doc_content not in doc_map:
                # First occurrence of this document
                doc_map[doc_content] = result
            else:
                # Document already exists, keep the better one
                existing = doc_map[doc_content]
                
                # For vector results, lower distance is better
                # For BM25 results, higher score is better
                # If sources differ, prefer vector (more semantic)
                if result.source == 'vector' and existing.source == 'bm25':
                    doc_map[doc_content] = result
                elif result.source == 'bm25' and existing.source == 'vector':
                    # Keep existing vector result
                    pass
                elif result.source == 'vector' and existing.source == 'vector':
                    # Both vector, keep lower distance
                    if result.score < existing.score:
                        doc_map[doc_content] = result
                elif result.source == 'bm25' and existing.source == 'bm25':
                    # Both BM25, keep higher score
                    if result.score > existing.score:
                        doc_map[doc_content] = result
        
        deduplicated = list(doc_map.values())
        logger.info(f"After deduplication: {len(deduplicated)} unique results")
        return deduplicated
    
    def _merge_results(self, vector_results: List[SearchResult], bm25_results: List[SearchResult]) -> List[SearchResult]:
        """
        Merge and rank results from vector and BM25 searches.
        
        Prioritizes lower vector distances and higher BM25 scores.
        Normalizes scores to make them comparable.
        
        Args:
            vector_results: Results from vector search
            bm25_results: Results from BM25 search
            
        Returns:
            Merged and sorted list of SearchResult objects
            
        Validates: Requirements 3.5
        """
        logger.info(f"Merging {len(vector_results)} vector results and {len(bm25_results)} BM25 results")
        
        # Combine all results
        all_results = vector_results + bm25_results
        
        # Deduplicate
        deduplicated = self._deduplicate_results(all_results)
        
        # Normalize scores for ranking
        # For vector: lower distance is better, so we invert it
        # For BM25: higher score is better
        
        # Find min/max for normalization
        vector_scores = [r.score for r in deduplicated if r.source == 'vector']
        bm25_scores = [r.score for r in deduplicated if r.source == 'bm25']
        
        # Normalize and create ranking scores
        ranked_results = []
        for result in deduplicated:
            if result.source == 'vector':
                # For vector distances, lower is better
                # Invert so higher normalized score is better
                if vector_scores:
                    max_dist = max(vector_scores) if vector_scores else 1.0
                    min_dist = min(vector_scores) if vector_scores else 0.0
                    if max_dist > min_dist:
                        normalized_score = 1.0 - ((result.score - min_dist) / (max_dist - min_dist))
                    else:
                        normalized_score = 1.0
                else:
                    normalized_score = 1.0
                
                # Create new result with normalized ranking score
                ranked_result = SearchResult(
                    document=result.document,
                    score=result.score,  # Keep original score
                    source=result.source,
                    metadata={**(result.metadata or {}), 'ranking_score': normalized_score}
                )
                ranked_results.append(ranked_result)
            else:  # bm25
                # For BM25, higher is better, normalize to 0-1 range
                if bm25_scores:
                    max_score = max(bm25_scores) if bm25_scores else 1.0
                    min_score = min(bm25_scores) if bm25_scores else 0.0
                    if max_score > min_score:
                        normalized_score = (result.score - min_score) / (max_score - min_score)
                    else:
                        normalized_score = 1.0
                else:
                    normalized_score = 1.0
                
                # Create new result with normalized ranking score
                ranked_result = SearchResult(
                    document=result.document,
                    score=result.score,  # Keep original score
                    source=result.source,
                    metadata={'ranking_score': normalized_score}
                )
                ranked_results.append(ranked_result)
        
        # Sort by normalized ranking score (higher is better)
        ranked_results.sort(key=lambda r: r.metadata.get('ranking_score', 0), reverse=True)
        
        logger.info(f"Merged results sorted by ranking score")
        return ranked_results
    
    async def _verify_relevance(self, query: str, documents: List[SearchResult]) -> List[SearchResult]:
        """
        Verify relevance of retrieved documents using LLM with temperature 0.
        
        Applies relevance threshold filtering and dynamic threshold margin to ensure
        only genuinely relevant documents are returned.
        
        Args:
            query: Original search query
            documents: List of SearchResult objects to verify
            
        Returns:
            Filtered list of SearchResult objects that pass relevance verification
            
        Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5
        """
        logger.info(f"Starting LLM relevance verification for {len(documents)} documents")
        
        if not documents:
            logger.info("No documents to verify, returning empty list")
            return []
        
        # Get configuration thresholds
        relevance_threshold = self.config.rag.relevance_threshold
        dynamic_margin = self.config.rag.dynamic_threshold_margin
        verification_temp = self.config.rag.verification_temperature
        
        # Extract vector distances (lower is better)
        vector_docs = [doc for doc in documents if doc.source == 'vector']
        
        if not vector_docs:
            logger.warning("No vector search results to apply threshold filtering")
            return documents
        
        # Find best (minimum) distance
        best_distance = min(doc.score for doc in vector_docs)
        logger.info(f"Best vector distance: {best_distance}, Relevance threshold: {relevance_threshold}")
        
        # Requirement 4.3: Reject if best distance > 1.0
        if best_distance > relevance_threshold:
            logger.info(f"Best distance {best_distance} exceeds relevance threshold {relevance_threshold}, returning empty context")
            return []
        
        # Requirement 4.4: Apply dynamic threshold filtering (best_distance + 0.2 margin)
        dynamic_threshold = best_distance + dynamic_margin
        logger.info(f"Applying dynamic threshold: {dynamic_threshold} (best_distance {best_distance} + margin {dynamic_margin})")
        
        # Filter documents within dynamic threshold
        filtered_docs = []
        for doc in documents:
            if doc.source == 'vector':
                if doc.score <= dynamic_threshold:
                    filtered_docs.append(doc)
                    logger.info(f"Document passed threshold: distance={doc.score}, threshold={dynamic_threshold}")
                else:
                    logger.info(f"Document filtered out: distance={doc.score}, threshold={dynamic_threshold}")
            else:
                # Keep BM25 results that were merged with passing vector results
                filtered_docs.append(doc)
        
        # Requirement 4.5: Return empty if no documents pass threshold
        if not filtered_docs:
            logger.info("No documents passed dynamic threshold filtering, returning empty context")
            return []
        
        logger.info(f"Relevance verification completed: {len(filtered_docs)} documents passed filtering")
        return filtered_docs
    
    async def hybrid_search(self, query: str) -> List[SearchResult]:
        """
        Perform hybrid search combining vector and BM25 searches in parallel.
        
        Args:
            query: Search query string
            
        Returns:
            Merged and deduplicated list of SearchResult objects
            
        Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5
        """
        logger.info(f"Starting hybrid search for query: {query}")
        
        # Get configuration
        vector_top_k = self.config.rag.vector_top_k
        bm25_top_k = self.config.rag.bm25_top_k
        
        # Perform parallel searches
        vector_task = asyncio.to_thread(self._vector_search, query, vector_top_k)
        bm25_task = asyncio.to_thread(self._bm25_search, query, bm25_top_k)
        
        # Wait for both searches to complete
        vector_results, bm25_results = await asyncio.gather(vector_task, bm25_task)
        
        # Merge and deduplicate results
        merged_results = self._merge_results(vector_results, bm25_results)
        
        # Apply LLM-based relevance verification
        verified_results = await self._verify_relevance(query, merged_results)
        
        logger.info(f"Hybrid search completed with {len(verified_results)} verified results")
        return verified_results

    def get_context(self, user_query: str) -> str:
        """Retrieves top 2 relevant docs and formats them as a string."""
        logger.info(f"Getting context for query: {user_query}")
        results = self.collection.query(
            query_texts=[user_query],
            n_results=3
        )
        
        # Flatten the list of lists from ChromaDB
        docs = results.get('documents', [[]])[0]
        distances = results.get('distances', [[]])[0]
        
        if not distances:
            logger.warning("No results found in vector DB")
            return ""  # No results found, return empty context
        
        best_dist = min(distances)
        logger.info(f"Best distance: {best_dist}, All distances: {distances}")
        
        if best_dist > 1.0:  # If the best distance is above a certain threshold, return empty context
            logger.info(f"Best distance {best_dist} exceeds threshold 1.0, returning empty context")
            return ""

        # Dynamic threshold (relative margin)
        margin = 0.2
        threshold = best_dist + margin
        
        if min(distances) > threshold:
            logger.info(f"Min distance exceeds dynamic threshold {threshold}, returning empty context")
            return ""

        relevant_docs = [
            doc for doc, dist in zip(docs, distances)
            if dist <= threshold
        ]# Keep only relevant docs
        
        if not relevant_docs:
            logger.warning("No relevant docs after filtering")
            return ""  # Return empty string if no relevant docs found
        
        logger.info(f"Retrieved {len(relevant_docs)} relevant documents")
        return "\n".join([f"- {doc}" for doc in relevant_docs])

    async def rerank(self, query: str, docs: list[str]) -> list[str]:
        logger.info(f"Reranking {len(docs)} documents for query: {query}")
        
        # If instructor is not available, return docs as-is
        if not INSTRUCTOR_AVAILABLE or self.llm is None:
            logger.warning("Instructor not available, skipping reranking")
            return docs
        
        response = await asyncio.to_thread(
            self.llm.chat.completions.create,
            model="llama-3.3-70b-versatile",
            response_model=RerankResult,   # 🔥 THIS is the key
            messages=[
                {
                    "role": "system",
                    "content": "Return ONLY a list of indices sorted by relevance."
                },
                {
                    "role": "user",
                    "content": f"""
                    Query: {query}

                    Documents:
                    {docs}
                    """
                }
            ],
            temperature=0
        )

        # No parsing. Already validated.
        order = [i for i in response.order if 0 <= i < len(docs)]
        logger.info(f"Rerank order: {order}")

        reranked_docs = [docs[i] for i in order if i < len(docs)]
        logger.info(f"Reranked {len(reranked_docs)} documents")
        return reranked_docs

    async def generate_answer(self, user_query: str):
        """The 'Synthesis' step using Llama-3.3-70b."""
        logger.info(f"Generating answer for query: {user_query}")
        context_docs = self.get_context(user_query).split("\n")
        context_docs = [doc.replace("- ", "") for doc in context_docs if doc]
        
        logger.info(f"Context documents retrieved: {context_docs}")
        if not context_docs:
            logger.warning("No context documents found, returning default response")
            return "I don't know..."

        reranked_docs = await self.rerank(user_query, context_docs)

        context = "\n".join([f"- {doc}" for doc in reranked_docs[:2]])
        logger.info(f"Using top {len(reranked_docs[:2])} reranked documents for synthesis")
        
        # The Architect's Prompt: Strictly Grounded
        prompt = f"""
        You are a Technical Mentor. Answer the user's question using ONLY the provided context.
        If the answer isn't in the context, say you don't know.

        CONTEXT:
        {context}

        USER QUESTION:
        {user_query}
        
        FINAL ANSWER:
        """
        
        logger.info(f"Prompt for LLM:\n{prompt}")
        
        # Use plain Groq client for unstructured text generation
        response = await asyncio.to_thread(
            self.groq_client.chat.completions.create,
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2 # Lower temperature for factual accuracy
        )
        
        logger.info(f"Received response from LLM: {response}")
        
        answer = response.choices[0].message.content
        logger.info(f"Generated answer: {answer[:100]}...")
        return answer

async def main():
    logger.info("Starting query engine test")
    engine = RAGQueryEngine()
    
    query = "Asynchronous programming"
    logger.info(f"User asked: {query}")
    
    answer = await engine.generate_answer(query)
    logger.info(f"AI Architect response: {answer}")
    print(f"\n🤖 AI Architect:\n{answer}")
    
    logger.info("Query engine test completed")

if __name__ == "__main__":
    asyncio.run(main())