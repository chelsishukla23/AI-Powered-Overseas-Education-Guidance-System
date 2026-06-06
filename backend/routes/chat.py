"""
Chat API Routes - FastAPI Endpoints for Chatbot

Provides REST API endpoints for the university guidance chatbot:
- POST /chat/start: Create new conversation session
- POST /chat/message: Send message and get response
- POST /chat/reset: Reset conversation history
- GET /chat/history/{session_id}: Get conversation history
- GET /chat/health: Health check for chatbot components

Usage:
    # In main.py:
    from backend.routes import chat
    app.include_router(chat.router, prefix="/chat", tags=["chatbot"])
"""

import logging
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from chatbot.agent import handle_message, health_check
from chatbot.sessions import (
    create_session, get_history, reset_session,
    get_session_info, delete_session
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


# Request/Response Models
class ChatStartRequest(BaseModel):
    """Request model for starting a new chat session"""
    user_id: Optional[str] = Field(None, description="Optional user identifier")
    user_profile: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional user profile (GPA, GRE, preferred countries, etc.)",
        example={
            "gpa": 3.5,
            "gre": 315,
            "toefl": 105,
            "preferred_countries": ["USA", "Canada"],
            "field": "Computer Science"
        }
    )


class ChatStartResponse(BaseModel):
    """Response model for session creation"""
    session_id: str
    message: str = "Chat session created successfully"


class ChatMessageRequest(BaseModel):
    """Request model for sending a message"""
    session_id: str = Field(..., description="Session identifier (use 'new' to create new session)")
    message: str = Field(..., min_length=1, max_length=2000, description="User message/question")
    user_profile: Optional[Dict[str, Any]] = Field(None, description="Optional user profile context")


class Source(BaseModel):
    """Source citation model"""
    id: str
    source: str
    excerpt: str
    url: Optional[str] = ""
    university: Optional[str] = ""
    program: Optional[str] = ""


class ChatMessageResponse(BaseModel):
    """Response model for message"""
    reply: str
    sources: list[Source]
    confidence: str
    session_id: str
    suggestions: list[str] = []
    method: Optional[str] = "openai"


class ChatResetRequest(BaseModel):
    """Request model for resetting conversation"""
    session_id: str


class ChatResetResponse(BaseModel):
    """Response model for reset"""
    session_id: str
    message: str = "Conversation reset successfully"


class ChatHistoryResponse(BaseModel):
    """Response model for conversation history"""
    session_id: str
    messages: list[Dict[str, Any]]
    session_info: Dict[str, Any]


# Rate limiting (simple in-memory)
_request_counts: Dict[str, int] = {}
MAX_REQUESTS_PER_SESSION = 50


def check_rate_limit(session_id: str) -> bool:
    """Simple rate limiting check"""
    count = _request_counts.get(session_id, 0)
    if count >= MAX_REQUESTS_PER_SESSION:
        return False
    _request_counts[session_id] = count + 1
    return True


# Endpoints

@router.post("/start", response_model=ChatStartResponse, status_code=status.HTTP_201_CREATED)
async def start_chat_session(request: ChatStartRequest):
    """
    Create a new chat session.
    
    Returns a unique session_id to use for subsequent messages.
    
    **Example:**
    ```
    POST /chat/start
    {
        "user_id": "user123",
        "user_profile": {
            "gpa": 3.7,
            "gre": 320,
            "preferred_countries": ["USA", "UK"]
        }
    }
    ```
    """
    try:
        session_id = create_session(
            user_id=request.user_id,
            user_profile=request.user_profile
        )
        
        logger.info(f"✅ Created new chat session: {session_id}")
        
        return ChatStartResponse(
            session_id=session_id,
            message="Chat session created successfully. You can now send messages using this session_id."
        )
    
    except Exception as e:
        logger.error(f"❌ Failed to create session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(request: ChatMessageRequest):
    """
    Send a message and receive a response from the chatbot.
    
    The chatbot will:
    1. Retrieve relevant context from the knowledge base
    2. Generate a grounded response using LLM
    3. Provide source citations and follow-up suggestions
    4. Store the conversation in session history
    
    **Example:**
    ```
    POST /chat/message
    {
        "session_id": "abc-123-def",
        "message": "What GRE score do I need for Stanford?",
        "user_profile": {
            "gpa": 3.5,
            "gre": 315
        }
    }
    ```
    
    **Response:**
    ```
    {
        "reply": "For Stanford's CS program, the average GRE score is around 325...",
        "sources": [...],
        "confidence": "High",
        "session_id": "abc-123-def",
        "suggestions": ["What are the application deadlines?", ...]
    }
    ```
    """
    try:
        # Rate limiting check
        if not check_rate_limit(request.session_id):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded for this session"
            )
        
        # Validate message
        if not request.message.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Message cannot be empty"
            )
        
        # Handle message through agent
        response = handle_message(
            session_id=request.session_id,
            user_message=request.message
        )
        
        if not response.get('success', True):
            error_msg = response.get('error', 'Failed to process message')
            logger.error(f"❌ Message handling failed: {error_msg}")
            
            # Return the error response with fallback reply if available
            if response.get('reply'):
                return ChatMessageResponse(
                    reply=response['reply'],
                    sources=[],
                    confidence=response.get('confidence', 'Low'),
                    session_id=request.session_id,
                    suggestions=[],
                    method='error'
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=error_msg
                )
        
        # Convert sources to Source models
        sources = [
            Source(
                id=s.get('id', ''),
                source=s.get('source', ''),
                excerpt=s.get('excerpt', ''),
                url=s.get('url', ''),
                university=s.get('university', ''),
                program=s.get('program', '')
            )
            for s in response.get('sources', [])
        ]
        
        logger.info(f"✅ Message processed successfully for session: {request.session_id}")
        
        return ChatMessageResponse(
            reply=response['reply'],
            sources=sources,
            confidence=response['confidence'],
            session_id=response['session_id'],
            suggestions=response.get('suggestions', []),
            method=response.get('method', 'openai')
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error processing message: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/reset", response_model=ChatResetResponse)
async def reset_chat_session(request: ChatResetRequest):
    """
    Reset/clear conversation history for a session.
    
    The session will remain active but all message history will be cleared.
    
    **Example:**
    ```
    POST /chat/reset
    {
        "session_id": "abc-123-def"
    }
    ```
    """
    try:
        reset_session(request.session_id)
        
        logger.info(f"🔄 Reset session: {request.session_id}")
        
        return ChatResetResponse(
            session_id=request.session_id,
            message="Conversation history cleared. You can start a fresh conversation."
        )
    
    except KeyError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session not found: {request.session_id}"
        )
    except Exception as e:
        logger.error(f"❌ Failed to reset session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset session: {str(e)}"
        )


@router.get("/history/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history(session_id: str):
    """
    Get conversation history for a session.
    
    Returns all messages in the session along with metadata.
    
    **Example:**
    ```
    GET /chat/history/abc-123-def
    ```
    """
    try:
        # Get messages with metadata
        messages = get_history(session_id)
        
        # Get session info
        session_info = get_session_info(session_id)
        
        logger.info(f"📜 Retrieved history for session: {session_id} ({len(messages)} messages)")
        
        return ChatHistoryResponse(
            session_id=session_id,
            messages=messages,
            session_info=session_info
        )
    
    except KeyError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session not found: {session_id}"
        )
    except Exception as e:
        logger.error(f"❌ Failed to get history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve history: {str(e)}"
        )


@router.delete("/session/{session_id}")
async def delete_chat_session(session_id: str):
    """
    Permanently delete a chat session.
    
    **Example:**
    ```
    DELETE /chat/session/abc-123-def
    ```
    """
    try:
        delete_session(session_id)
        logger.info(f"🗑️ Deleted session: {session_id}")
        
        return {"message": f"Session {session_id} deleted successfully"}
    
    except Exception as e:
        logger.error(f"❌ Failed to delete session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete session: {str(e)}"
        )


@router.get("/health")
async def get_health_status():
    """
    Check health status of all chatbot components.
    
    Returns status of:
    - RAG index (knowledge base)
    - LLM (OpenAI or local fallback)
    - Session management
    
    **Example:**
    ```
    GET /chat/health
    ```
    
    **Response:**
    ```
    {
        "overall": "healthy",
        "components": {
            "rag_index": {"status": "healthy", "details": {...}},
            "llm": {"status": "healthy", "mode": "openai"},
            "sessions": {"status": "healthy", "active_sessions": 5}
        }
    }
    ```
    """
    try:
        health_status = health_check()
        logger.info("🏥 Health check completed")
        return health_status
    
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return {
            "overall": "unhealthy",
            "error": str(e)
        }


# Root endpoint for chat API info
@router.get("/")
async def chat_api_info():
    """
    Get information about the Chat API.
    """
    return {
        "name": "University Guidance Chatbot API",
        "version": "1.0.0",
        "description": "AI-powered chatbot for university admissions guidance",
        "endpoints": {
            "POST /chat/start": "Create new chat session",
            "POST /chat/message": "Send message and get response",
            "POST /chat/reset": "Reset conversation history",
            "GET /chat/history/{session_id}": "Get conversation history",
            "DELETE /chat/session/{session_id}": "Delete session",
            "GET /chat/health": "Check system health"
        },
        "documentation": "/docs"
    }


# Export router
__all__ = ["router"]
