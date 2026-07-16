from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    """
    Request model for /chat endpoint
    - message: User message (cannot be empty)
    - session_id: Session ID for conversation history
    - provider: Optional provider (default: groq)
    """
    message: str = Field(
        ..., 
        min_length=1, 
        description="User message (cannot be empty)"
    )
    session_id: str = Field(
        ..., 
        description="Session ID for conversation history"
    )
    provider: Optional[str] = Field(
        "groq", 
        description="Provider: groq, openai, or together (default: groq)"
    )

class ChatResponse(BaseModel):
    """
    Response model for /chat endpoint
    """
    response: str
    session_id: str
    provider: str
    message_count: int  # Optional: shows how many messages in conversation