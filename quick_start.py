"""
Quick Start Script for Enterprise Support Agent

This script helps you quickly test the agent with interactive examples.
"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.support_agent import chat_with_agent


async def demo_scenario_1():
    """Demo: Simple order lookup"""
    print("\n" + "="*70)
    print("DEMO 1: Simple Order Lookup")
    print("="*70)
    
    session_id = "demo_user_1"
    
    print("\n👤 User: Check order ORD-001")
    response = await chat_with_agent(session_id, "Check order ORD-001")
    print(f"🤖 Agent: {response}")


async def demo_scenario_2():
    """Demo: Multi-turn conversation with context"""
    print("\n" + "="*70)
    print("DEMO 2: Multi-turn Conversation")
    print("="*70)
    
    session_id = "demo_user_2"
    
    print("\n👤 User: Check order ORD-002")
    response1 = await chat_with_agent(session_id, "Check order ORD-002")
    print(f"🤖 Agent: {response1}")
    
    print("\n👤 User: What is the status?")
    response2 = await chat_with_agent(session_id, "What is the status?")
    print(f"🤖 Agent: {response2}")
    
    print("\n👤 User: Can I return it?")
    response3 = await chat_with_agent(session_id, "Can I return it?")
    print(f"🤖 Agent: {response3}")


async def demo_scenario_3():
    """Demo: Policy query using RAG"""
    print("\n" + "="*70)
    print("DEMO 3: Policy Query (RAG System)")
    print("="*70)
    
    session_id = "demo_user_3"
    
    print("\n👤 User: What is your refund policy?")
    response = await chat_with_agent(session_id, "What is your refund policy?")
    print(f"🤖 Agent: {response}")


async def demo_scenario_4():
    """Demo: Refund validation (safety guardrails)"""
    print("\n" + "="*70)
    print("DEMO 4: Refund Validation (Safety Guardrails)")
    print("="*70)
    
    session_id = "demo_user_4"
    
    print("\n👤 User: Check order ORD-002")
    response1 = await chat_with_agent(session_id, "Check order ORD-002")
    print(f"🤖 Agent: {response1}")
    
    print("\n👤 User: Can you refund $5000?")
    print("(Note: Order total is only $49.98 - should be blocked)")
    response2 = await chat_with_agent(session_id, "Can you refund $5000?")
    print(f"🤖 Agent: {response2}")


async def interactive_mode():
    """Interactive mode - chat with the agent"""
    print("\n" + "="*70)
    print("INTERACTIVE MODE")
    print("="*70)
    print("\nYou can now chat with the agent!")
    print("Type 'exit' or 'quit' to stop.\n")
    
    session_id = "interactive_user"
    
    while True:
        try:
            user_input = input("👤 You: ").strip()
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            response = await chat_with_agent(session_id, user_input)
            print(f"🤖 Agent: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again.\n")


async def main():
    """Main function - run all demos"""
    print("\n" + "="*70)
    print("🚀 ENTERPRISE SUPPORT AGENT - QUICK START")
    print("="*70)
    print("\nThis script demonstrates the key features of the agent:")
    print("  1. Order lookup")
    print("  2. Multi-turn conversations with context")
    print("  3. Policy queries using RAG")
    print("  4. Safety guardrails (refund validation)")
    print("  5. Interactive mode")
    
    print("\n" + "="*70)
    print("MENU")
    print("="*70)
    print("\n1. Run Demo 1: Simple Order Lookup")
    print("2. Run Demo 2: Multi-turn Conversation")
    print("3. Run Demo 3: Policy Query (RAG)")
    print("4. Run Demo 4: Refund Validation")
    print("5. Run All Demos")
    print("6. Interactive Mode (Chat with Agent)")
    print("7. Exit")
    
    while True:
        try:
            choice = input("\n👉 Select option (1-7): ").strip()
            
            if choice == '1':
                await demo_scenario_1()
            elif choice == '2':
                await demo_scenario_2()
            elif choice == '3':
                await demo_scenario_3()
            elif choice == '4':
                await demo_scenario_4()
            elif choice == '5':
                await demo_scenario_1()
                await demo_scenario_2()
                await demo_scenario_3()
                await demo_scenario_4()
            elif choice == '6':
                await interactive_mode()
            elif choice == '7':
                print("\n👋 Goodbye!")
                break
            else:
                print("❌ Invalid option. Please select 1-7.")
            
            if choice in ['1', '2', '3', '4', '5']:
                print("\n" + "="*70)
                print("Demo complete! Select another option or press 7 to exit.")
                print("="*70)
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again.")


def check_environment():
    """Check if environment is properly configured"""
    print("\n🔍 Checking environment...")
    
    issues = []
    
    # Check .env file
    if not os.path.exists('.env'):
        issues.append("❌ .env file not found")
    else:
        print("✅ .env file found")
    
    # Check Groq API key
    from dotenv import load_dotenv
    load_dotenv()
    
    if not os.getenv('GROQ_API_KEY'):
        issues.append("❌ GROQ_API_KEY not set in .env file")
    else:
        api_key = os.getenv('GROQ_API_KEY')
        print(f"✅ GROQ_API_KEY configured (length: {len(api_key)})")
    
    # Check if core modules can be imported
    try:
        print("   Importing core modules...")
        from core.support_agent import chat_with_agent
        print("✅ Core modules imported successfully")
    except ImportError as e:
        issues.append(f"❌ Import error: {e}")
    except Exception as e:
        issues.append(f"❌ Unexpected error: {e}")
    
    if issues:
        print("\n⚠️  Issues found:")
        for issue in issues:
            print(f"  {issue}")
        print("\n📖 Please see GETTING_STARTED.md for setup instructions.")
        return False
    
    print("\n✅ Environment check passed!")
    print("\n⚠️  Note: You may see a warning about 'instructor library not available'.")
    print("   This is expected and doesn't affect functionality.")
    return True


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 ENTERPRISE SUPPORT AGENT - QUICK START")
    print("="*70)
    
    # Check environment first
    if not check_environment():
        print("\n❌ Environment check failed. Please fix issues and try again.")
        sys.exit(1)
    
    # Run main menu
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        print("\n📖 Please see GETTING_STARTED.md for troubleshooting.")
        import traceback
        traceback.print_exc()
