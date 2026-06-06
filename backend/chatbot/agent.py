"""
Agent Module - Core Orchestration

Handles incoming user messages and orchestrates the full RAG pipeline:
1. Load session context
2. Retrieve relevant passages
3. Build LLM prompt with context
4. Generate response (OpenAI or fallback)
5. Extract sources and confidence
6. Save to session history

Usage:
    response = handle_message(
        session_id="abc-123",
        user_message="Which universities accept 7.8 GPA?"
    )
"""

import logging
from typing import Dict, Any, Optional, List
import time

from .rag import retrieve, get_index_stats
from .llm_client import (
    call_openai_chat,
    local_generate,
    build_chat_messages,
    sanitize_input,
    extract_confidence,
    test_llm_connection
)
from .sessions import (
    get_session,
    append_message,
    get_chat_context,
    get_session_info
)

logger = logging.getLogger(__name__)

# Configuration
DEFAULT_TOP_K = 5
MAX_INPUT_LENGTH = 2000
CACHE_ENABLED = True

# Simple LRU cache for repeated queries
_query_cache: Dict[str, Dict[str, Any]] = {}
_cache_max_size = 50


def handle_message(
    session_id: str,
    user_message: str,
    context_summary_flag: bool = False,
    force_refresh: bool = False
) -> Dict[str, Any]:
    """
    Handle a user message and return AI response.
    
    Args:
        session_id: Session identifier
        user_message: User's input message
        context_summary_flag: Include session summary in response
        force_refresh: Skip cache and force new retrieval
        
    Returns:
        Dict with:
            - reply: Assistant response text
            - sources: List of source citations
            - confidence: High/Medium/Low
            - session_id: Session ID
            - metadata: Additional info (tokens, timing, etc.)
            
    Example:
        >>> response = handle_message(
        ...     session_id="abc",
        ...     user_message="Tell me about MIT"
        ... )
        >>> print(response['reply'])
    """
    start_time = time.time()
    
    # Validate session
    session = get_session(session_id)
    if not session:
        return {
            "error": "Invalid or expired session",
            "session_id": session_id,
            "success": False
        }
    
    # Sanitize input
    user_message = sanitize_input(user_message, max_length=MAX_INPUT_LENGTH)
    
    if not user_message:
        return {
            "error": "Empty message",
            "session_id": session_id,
            "success": False
        }
    
    logger.info(f"📨 Processing message in session {session_id[:8]}...")
    
    # Check cache (if enabled and not forcing refresh)
    cache_key = f"{session_id}_{user_message[:100]}"
    if CACHE_ENABLED and not force_refresh and cache_key in _query_cache:
        logger.info("⚡ Cache hit, returning cached response")
        cached = _query_cache[cache_key]
        cached['cached'] = True
        return cached
    
    try:
        # Step 1: Retrieve relevant passages
        logger.info("🔍 Retrieving relevant passages...")
        passages = retrieve(
            query=user_message,
            top_k=DEFAULT_TOP_K,
            min_score=0.1  # Minimum relevance threshold
        )
        
        if not passages:
            logger.warning("⚠️ No relevant passages found")
        else:
            logger.info(f"✅ Retrieved {len(passages)} passages")
        
        # Step 2: Get conversation context
        conversation_history = get_chat_context(session_id, max_turns=3)
        user_profile = session.get('user_profile', {})
        
        # Step 3: Try OpenAI first
        llm_result = None
        used_fallback = False
        
        logger.info("🤖 Calling LLM...")
        messages = build_chat_messages(
            query=user_message,
            passages=passages,
            conversation_history=conversation_history,
            user_profile=user_profile
        )
        
        llm_result = call_openai_chat(
            messages=messages,
            temperature=0.2,
            max_tokens=500
        )
        
        # Step 4: Fallback if OpenAI failed
        if not llm_result.get('success'):
            logger.warning("⚠️ OpenAI unavailable, using local fallback")
            used_fallback = True
            response_text = local_generate(
                prompt=user_message,
                passages=passages,
                max_words=300
            )
        else:
            response_text = llm_result['text']
        
        # Step 5: Extract metadata
        confidence = extract_confidence(response_text)
        
        # Build sources list
        sources = []
        for i, passage in enumerate(passages[:5], 1):
            source_info = {
                "id": passage.get('id', f"source_{i}"),
                "source": passage.get('source', 'Unknown'),
                "excerpt": passage.get('text', '')[:200] + "...",
                "score": round(passage.get('score', 0), 3),
                "url": passage.get('metadata', {}).get('url', ''),
                "program_id": passage.get('metadata', {}).get('program_id', ''),
                "university": passage.get('metadata', {}).get('university', ''),
                "source_type": passage.get('source_type', 'unknown')
            }
            sources.append(source_info)
        
        # Step 6: Generate follow-up suggestions
        suggestions = generate_suggestions(user_message, passages, response_text)
        
        # Step 7: Save to session history
        append_message(
            session_id=session_id,
            role="user",
            content=user_message
        )
        
        append_message(
            session_id=session_id,
            role="assistant",
            content=response_text,
            metadata={
                "sources": sources,
                "confidence": confidence,
                "used_fallback": used_fallback
            }
        )
        
        # Build response
        elapsed_time = time.time() - start_time
        
        response = {
            "success": True,
            "reply": response_text,
            "sources": sources,
            "confidence": confidence,
            "suggestions": suggestions,
            "session_id": session_id,
            "method": "local_fallback" if used_fallback else "openai",
            "metadata": {
                "passages_retrieved": len(passages),
                "used_fallback": used_fallback,
                "processing_time": round(elapsed_time, 2),
                "tokens": llm_result.get('tokens') if llm_result else None
            }
        }
        
        # Add to cache
        if CACHE_ENABLED:
            _update_cache(cache_key, response)
        
        logger.info(f"✅ Response generated in {elapsed_time:.2f}s")
        return response
        
    except Exception as e:
        logger.error(f"❌ Error in handle_message: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e),
            "reply": "I apologize, but I encountered an error processing your request. Please try again.",
            "session_id": session_id,
            "sources": [],
            "confidence": "Low",
            "suggestions": [],
            "method": "error"
        }


def generate_suggestions(
    user_message: str,
    passages: List[Dict[str, Any]],
    response_text: str
) -> List[str]:
    """
    Generate follow-up question suggestions.
    
    Args:
        user_message: Original user query
        passages: Retrieved passages
        response_text: Generated response
        
    Returns:
        List of 2-3 suggested questions
    """
    suggestions = []
    
    # Extract universities and programs from passages
    universities = set()
    programs = set()
    countries = set()
    
    for passage in passages[:3]:
        meta = passage.get('metadata', {})
        if meta.get('university'):
            universities.add(meta['university'])
        if meta.get('program'):
            programs.add(meta['program'])
        if meta.get('country'):
            countries.add(meta['country'])
    
    # Generate contextual suggestions
    if universities:
        univ = list(universities)[0]
        suggestions.append(f"What are the admission requirements for {univ}?")
    
    if programs:
        prog = list(programs)[0]
        suggestions.append(f"Tell me more about {prog}")
    
    if countries:
        country = list(countries)[0]
        suggestions.append(f"What scholarships are available in {country}?")
    
    # Default suggestions
    default_suggestions = [
        "How can I improve my application profile?",
        "What documents do I need for applications?",
        "Tell me about visa requirements",
        "Compare top universities for my profile"
    ]
    
    # Fill up to 3 suggestions
    while len(suggestions) < 3:
        for s in default_suggestions:
            if s not in suggestions:
                suggestions.append(s)
                break
        if len(suggestions) >= 3:
            break
    
    return suggestions[:3]


def health_check() -> Dict[str, Any]:
    """
    Check health status of all chatbot components.
    
    Returns:
        Dict with component status
    """
    status = {
        "overall": "healthy",
        "components": {}
    }
    
    # Check index
    try:
        index_stats = get_index_stats()
        status['components']['index'] = {
            "status": "ok" if index_stats.get('loaded') else "error",
            "details": index_stats
        }
        if not index_stats.get('loaded'):
            status['overall'] = "degraded"
    except Exception as e:
        status['components']['index'] = {
            "status": "error",
            "error": str(e)
        }
        status['overall'] = "degraded"
    
    # Check LLM
    try:
        llm_status = test_llm_connection()
        status['components']['llm'] = {
            "status": "ok" if llm_status.get('available') else "fallback",
            "details": llm_status
        }
        if not llm_status.get('available'):
            status['overall'] = "degraded"
    except Exception as e:
        status['components']['llm'] = {
            "status": "fallback",
            "error": str(e)
        }
    
    # Check embeddings
    try:
        from .embeddings import get_embedding_info
        embed_info = get_embedding_info()
        status['components']['embeddings'] = {
            "status": "ok",
            "details": embed_info
        }
    except Exception as e:
        status['components']['embeddings'] = {
            "status": "error",
            "error": str(e)
        }
        status['overall'] = "unhealthy"
    
    return status


def _update_cache(key: str, value: Dict[str, Any]) -> None:
    """Update query cache with LRU eviction."""
    global _query_cache
    
    if len(_query_cache) >= _cache_max_size:
        # Remove oldest entry
        _query_cache.pop(next(iter(_query_cache)))
    
    _query_cache[key] = value


def clear_cache() -> None:
    """Clear the query cache."""
    global _query_cache
    _query_cache = {}
    logger.info("🧹 Query cache cleared")


# Initialize
logger.info("🤖 Agent module initialized")
