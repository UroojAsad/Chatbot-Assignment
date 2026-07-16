from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional

from models import ChatRequest, ChatResponse
from auth import verify_token
from chatbot import Chatbot

# Create FastAPI app with metadata
app = FastAPI(
    title="Python Coding Tutor Chatbot API",
    description="A chatbot API with conversation memory and multiple provider support",
    version="1.0.0"
)

# Store chatbot instances for different providers (singleton pattern)
chatbots = {}

def get_chatbot(provider: str) -> Chatbot:
    """
    Get or create a chatbot instance for a provider
    This ensures we reuse the same instance for efficiency
    """
    if provider not in chatbots:
        chatbots[provider] = Chatbot(provider)
    return chatbots[provider]

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "message": "Python Coding Tutor Chatbot API",
        "version": "1.0.0",
        "providers": ["openai", "groq", "together"],
        "default_provider": "groq"
    }

@app.get("/health")
async def health_check():
    """Simple health check for monitoring"""
    return {"status": "healthy"}

@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    token: str = Depends(verify_token)  # ✅ Auth check using Depends()
):
    """
    Chat endpoint - takes a user message and returns the chatbot's response.
    
    Requirements:
    - ✅ Accepts user message (validated by Pydantic - not empty)
    - ✅ Accepts optional provider (defaults to groq)
    - ✅ Maintains conversation history per session
    - ✅ Token-based authorization (Bearer token)
    - ✅ Uses Depends() for reusable auth check
    """
    
    try:
        # Log the request (for debugging)
        print(f"📨 Request received:")
        print(f"   Session: {request.session_id}")
        print(f"   Provider: {request.provider}")
        print(f"   Message: {request.message[:50]}...")
        
        # Get the chatbot for the requested provider
        bot = get_chatbot(request.provider)
        
        # Get response (maintains conversation history internally)
        response = bot.get_response(request.session_id, request.message)
        
        # Get message count for this session
        message_count = bot.get_conversation_length(request.session_id)
        
        # Return response with metadata
        return ChatResponse(
            response=response,
            session_id=request.session_id,
            provider=request.provider,
            message_count=message_count
        )
        
    except ValueError as e:
        # Handle validation errors (e.g., invalid provider)
        raise HTTPException(status_code=400, detail=str(e))
        
    except Exception as e:
        # Handle unexpected errors
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.delete("/session/{session_id}")
async def clear_session(
    session_id: str,
    provider: Optional[str] = "groq",
    token: str = Depends(verify_token)
):
    """
    Clear conversation history for a specific session
    """
    try:
        bot = get_chatbot(provider)
        success = bot.clear_conversation(session_id)
        
        if success:
            return {"message": f"Session '{session_id}' cleared successfully"}
        else:
            return {"message": f"Session '{session_id}' not found"}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sessions")
async def list_sessions(token: str = Depends(verify_token)):
    """
    List all active sessions (useful for debugging)
    """
    sessions = {}
    for provider, bot in chatbots.items():
        sessions[provider] = {
            "active_sessions": list(bot.conversations.keys()),
            "total_sessions": len(bot.conversations)
        }
    
    return {
        "total_providers": len(sessions),
        "sessions": sessions
    }

@app.get("/session/{session_id}/history")
async def get_session_history(
    session_id: str,
    provider: Optional[str] = "groq",
    token: str = Depends(verify_token)
):
    """
    Get the full conversation history for a session (for debugging)
    """
    try:
        bot = get_chatbot(provider)
        
        if session_id in bot.conversations:
            return {
                "session_id": session_id,
                "provider": provider,
                "message_count": len(bot.conversations[session_id]),
                "conversation": bot.conversations[session_id]
            }
        else:
            return {"message": f"Session '{session_id}' not found"}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))