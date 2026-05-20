import os
import sys
import asyncio
import instructor
from groq import Groq
from typing import List, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import chromadb

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.GetLogger import GetLogger

# Initialize logger
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
logger_instance = GetLogger(log_dir, "ingestor.log", file_handler=True, logger_name="ingestor")
logger = logger_instance.logger

# 1. SCHEMA DEFINITION
class KnowledgeBit(BaseModel):
    concept: str = Field(description="The unique name of the concept (lowercase, no spaces)")
    summary: str = Field(description="A concise 1-sentence technical explanation")
    importance: int = Field(ge=1, le=10)

# 2. THE ARCHITECT'S INGESTOR
class GroqIngestor:
    def __init__(self):
        logger.info("Initializing GroqIngestor")
        # Initialize Groq with Instructor for Structured Outputs
        self.client = instructor.from_groq(Groq(api_key=os.getenv("GROQ_API_KEY")), mode=instructor.Mode.JSON)
        logger.info("Groq client with instructor initialized")
        
        # Initialize Vector DB
        self.db_client = chromadb.PersistentClient(path="./db/knowledge_base")
        self.collection = self.db_client.get_or_create_collection(name="tech_knowledge")
        logger.info(f"ChromaDB collection 'tech_knowledge' initialized with {self.collection.count()} items")
        
        # Local cache to handle the "AI" vs "Artificial Intelligence" problem (Deduplication)
        self.seen_concepts = {}
        logger.info("Deduplication cache initialized") 

    def chunk_text(self, text: str, size: int = 500) -> List[str]:
        """Splits text into fixed-size chunks for context window management."""
        chunks = [text[i:i+size] for i in range(0, len(text), size)]
        logger.info(f"Split text into {len(chunks)} chunks of size {size}")
        return chunks

    async def extract_knowledge(self, sem: asyncio.Semaphore, text_chunk: str) -> Optional[KnowledgeBit]:
        """Calls Groq Llama-3.1-8b to turn raw text into Pydantic models."""
        async with sem:
            try:
                logger.info(f"Extracting knowledge from chunk: {text_chunk[:50]}...")
                # Note: instructor-groq is synchronous by default, 
                # we wrap in to_thread to keep our loop async-friendly.
                result = await asyncio.to_thread(
                    self.client.chat.completions.create,
                    model="llama-3.1-8b-instant",
                    response_model=KnowledgeBit,
                    messages=[{"role": "user", "content": f"Extract the core concept from this: {text_chunk}"}]
                )
                logger.info(f"Successfully extracted concept: {result.concept}")
                return result
            except Exception as e:
                logger.error(f"Error extracting knowledge from chunk '{text_chunk[:30]}...': {e}", exc_info=True)
                return None

    async def save_to_db(self, bit: KnowledgeBit):
        """Standardized save logic with basic deduplication."""
        concept_id = bit.concept.lower().replace(" ", "_")
        logger.info(f"Saving to DB: {bit.concept} (ID: {concept_id})")
        
        # Deduplication Logic: If concept exists, merge summaries
        if concept_id in self.seen_concepts:
            logger.info(f"Merging duplicate concept: {concept_id}")
            existing_summary = self.seen_concepts[concept_id]
            # Simple merge (In production, you'd use an LLM to re-summarize)
            new_summary = f"{existing_summary} Also: {bit.summary}"[:500] 
            self.seen_concepts[concept_id] = new_summary
        else:
            logger.info(f"New concept added to cache: {concept_id}")
            self.seen_concepts[concept_id] = bit.summary

        try:
            self.collection.upsert(
                documents=[self.seen_concepts[concept_id]],
                metadatas=[{"importance": bit.importance}],
                ids=[concept_id]
            )
            logger.info(f"Successfully upserted concept to DB: {concept_id}")
        except Exception as e:
            logger.error(f"DB Error saving concept '{concept_id}': {e}", exc_info=True)

# 3. COORDINATION LOGIC
async def main():
    logger.info("Starting ingestor main process")
    ingestor = GroqIngestor()
    sem = asyncio.Semaphore(3) # Groq free tier has strict rate limits
    logger.info("Semaphore initialized with limit of 3")
    
    large_text = """
    Asynchronous programming in Python is handled by the asyncio library. 
    It allows for non-blocking I/O operations. Meanwhile, Vector Databases 
    like ChromaDB are essential for storing high-dimensional embeddings. 
    Asyncio makes networking tasks much faster by not waiting for responses.
    """
    logger.info(f"Processing text of length {len(large_text)}")
    
    # Process Flow
    chunks = ingestor.chunk_text(large_text)
    tasks = [ingestor.extract_knowledge(sem, c) for c in chunks]
    logger.info(f"Created {len(tasks)} extraction tasks")
    
    results = await asyncio.gather(*tasks)
    logger.info(f"Completed extraction, got {len([r for r in results if r])} valid results")
    
    for bit in results:
        if bit:
            await ingestor.save_to_db(bit)
    
    final_count = ingestor.collection.count()
    logger.info(f"Ingestion complete. DB now contains {final_count} items")
    print(f"\n🚀 Ingestion Complete. DB now contains: {final_count} items.")

if __name__ == "__main__":
    asyncio.run(main())