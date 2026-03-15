"""
Local Test for AI Calling Agent (Without Twilio/Ngrok)

This script simulates a phone call conversation locally.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

async def test_calling_agent():
    """Test the calling agent directly"""
    print("=" * 60)
    print("  AI Calling Agent - Local Test")
    print("=" * 60)
    print()
    
    try:
        # Import the agent
        from agents.calling_agent import get_agent, initialize_agent
        
        print("✓ Initializing AI Agent...")
        agent = initialize_agent(
            whisper_model="whisper-1",
            gpt_model="gpt-4o",
            elevenlabs_voice="rachel"
        )
        print("✓ Agent initialized!")
        print()
        
        # Test conversation
        print("-" * 60)
        print("Testing Conversation:")
        print("-" * 60)
        
        test_messages = [
            "Hello, I need help with my account",
            "What are your business hours?",
            "Can I book an appointment?",
            "Thank you, goodbye"
        ]
        
        call_sid = "TEST_CALL_001"
        
        for i, message in enumerate(test_messages, 1):
            print(f"\n[Caller] Message {i}: {message}")
            
            # Get AI response
            conversation = agent._get_or_create_conversation(call_sid)
            conversation.add_message("user", message)
            
            ai_response = await agent.gpt_service.chat(
                message=message,
                conversation_history=conversation.get_history()
            )
            
            print(f"[AI] Response: {ai_response}")
            
            conversation.add_message("assistant", ai_response)
        
        print()
        print("-" * 60)
        print("✓ Test completed successfully!")
        print("-" * 60)
        
        # Show transcript
        print("\nFull Transcript:")
        print(conversation.get_full_transcript())
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_calling_agent())
    print()
    if success:
        print("🎉 All tests passed! Your AI agent is working!")
    else:
        print("❌ Tests failed. Check the error above.")
    
    input("\nPress Enter to exit...")
