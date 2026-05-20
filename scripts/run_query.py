import asyncio
import sys
import os

# Add the project root to sys.path so we can import from 'core'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.query_engine import RAGQueryEngine

async def main():
    # Initialize the engine
    engine = RAGQueryEngine()
    
    # Check if a query was provided via command line, else use default
    user_query = sys.argv[1] if len(sys.argv) > 1 else "Explain asyncio simply."
    
    print(f"🔎 Testing Query: {user_query}")
    print("-" * 30)
    
    try:
        answer = await engine.generate_answer(user_query)
        print(f"\n🤖 AI Architect Response:\n{answer}")
    except Exception as e:
        print(f"❌ Error during query: {e}")

if __name__ == "__main__":
    asyncio.run(main())