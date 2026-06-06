"""
AI-Powered University Guidance Chatbot Package

This package provides conversational Q&A about universities, application steps,
scholarships, visa rules, and personalized recommendations using RAG (Retrieval-Augmented Generation).

Components:
- knowledge_builder: Builds searchable knowledge base from CSV data and FAQ
- embeddings: Text embedding utilities (OpenAI or sentence-transformers)  
- rag: Retrieval logic for finding relevant context
- llm_client: LLM interface (OpenAI Chat Completions with local fallback)
- agent: Core orchestration for handling user messages
- sessions: Conversation session management
"""

__version__ = "1.0.0"
__author__ = "University Recommendation System"

from .agent import handle_message
from .sessions import get_history, reset_session
from .embeddings import get_embedding, batch_embeddings

__all__ = [
    "handle_message",
    "get_history", 
    "reset_session",
    "get_embedding",
    "batch_embeddings"
]