import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Ensure 'core' is importable
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.query_engine import RAGQueryEngine
from utils.GetLogger import GetLogger

# Initialize logger
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
logger_instance = GetLogger(log_dir, "api.log", file_handler=True, logger_name="api_main")
logger = logger_instance.logger

# Initialize FastAPI app
app = FastAPI(
    title="Architect-RAG API",
    description="Production-grade RAG service for technical documentation.",
    version="1.0.0"
)

logger.info("FastAPI application initialized")

# Global engine instance
engine = RAGQueryEngine()
logger.info("RAGQueryEngine instance created")

# --- Pydantic Schemas ---
class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str
    status: str = "success"

# --- Endpoints ---
@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {"message": "RAG API is live. Use /ask to query the knowledge base."}

@app.post("/ask", response_model=QueryResponse)
async def ask_rag(request: QueryRequest):
    """
    Endpoint to query the RAG system.
    Processes: Semantic Search -> Reranking -> Synthesis.
    """
    logger.info(f"Received query request: {request.question}")
    
    if not request.question.strip():
        logger.warning("Empty question received")
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    
    try:
        answer = await engine.generate_answer(request.question)
        logger.info(f"Successfully generated answer for query: {request.question[:50]}...")
        return QueryResponse(answer=answer)
    except Exception as e:
        logger.error(f"API Error processing query '{request.question}': {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal Server Error processing your request.")

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting uvicorn server on 0.0.0.0:8000")
    # Run the server
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)