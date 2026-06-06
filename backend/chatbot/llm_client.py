"""
LLM Client Module

Provides interface to OpenAI Chat Completions API with local fallback.

Features:
- Primary: OpenAI Chat Completions (GPT-4o-mini, GPT-4)
- Fallback: Template-based generation with retrieved passages
- Retry logic with exponential backoff
- Error handling and rate limit detection

Usage:
    messages = [
        {"role": "system", "content": "You are a helpful assistant"},
        {"role": "user", "content": "Tell me about MIT"}
    ]
    response = call_openai_chat(messages)
"""

import os
import time
import logging
from typing import List, Dict, Any, Optional
import re

logger = logging.getLogger(__name__)

# Configuration
DEFAULT_MODEL = "gpt-4o-mini"  # Fast and cost-effective
FALLBACK_MODEL = "gpt-3.5-turbo"
MAX_RETRIES = 3
RETRY_DELAY = 1.0  # seconds


def call_openai_chat(
    messages: List[Dict[str, str]],
    temperature: float = 0.2,
    max_tokens: int = 500,
    model: Optional[str] = None
) -> Dict[str, Any]:
    """
    Call OpenAI Chat Completions API with retry logic.
    
    Args:
        messages: List of message dicts with 'role' and 'content'
        temperature: Sampling temperature (0.0-2.0)
        max_tokens: Maximum tokens in response
        model: Model name override
        
    Returns:
        Dict with 'success', 'text', 'model', 'tokens', 'error'
        
    Example:
        >>> result = call_openai_chat([
        ...     {"role": "user", "content": "Hello!"}
        ... ])
        >>> print(result['text'])
    """
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_key:
        logger.warning("⚠️ OPENAI_API_KEY not set, using fallback")
        return {
            "success": False,
            "error": "OPENAI_API_KEY not configured",
            "fallback": True
        }
    
    try:
        import openai
        openai.api_key = openai_key
        
        # Use provided model or default
        model_name = model or os.getenv("LLM_MODEL", DEFAULT_MODEL)
        
        # Retry loop
        for attempt in range(MAX_RETRIES):
            try:
                response = openai.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    top_p=0.95,
                    frequency_penalty=0.0,
                    presence_penalty=0.0
                )
                
                # Extract response
                assistant_message = response.choices[0].message.content
                finish_reason = response.choices[0].finish_reason
                
                result = {
                    "success": True,
                    "text": assistant_message.strip(),
                    "model": model_name,
                    "tokens": {
                        "prompt": response.usage.prompt_tokens,
                        "completion": response.usage.completion_tokens,
                        "total": response.usage.total_tokens
                    },
                    "finish_reason": finish_reason
                }
                
                logger.info(f"✅ OpenAI response: {response.usage.total_tokens} tokens, model={model_name}")
                return result
                
            except openai.RateLimitError as e:
                logger.warning(f"⚠️ Rate limit hit (attempt {attempt+1}/{MAX_RETRIES})")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (2 ** attempt))  # Exponential backoff
                else:
                    return {
                        "success": False,
                        "error": "Rate limit exceeded",
                        "fallback": True
                    }
            
            except openai.APIError as e:
                logger.error(f"❌ OpenAI API error: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    return {
                        "success": False,
                        "error": f"API error: {str(e)}",
                        "fallback": True
                    }
        
    except ImportError:
        logger.error("❌ openai package not installed! Run: pip install openai")
        return {
            "success": False,
            "error": "OpenAI package not installed",
            "fallback": True
        }
    except Exception as e:
        logger.error(f"❌ Unexpected error calling OpenAI: {e}")
        return {
            "success": False,
            "error": str(e),
            "fallback": True
        }


def local_generate(
    prompt: str,
    passages: List[Dict[str, Any]],
    max_words: int = 300
) -> str:
    """
    Generate response using local template-based approach (fallback).
    
    Args:
        prompt: User query
        passages: Retrieved context passages
        max_words: Maximum words in response
        
    Returns:
        Generated response text
        
    Note:
        This is a simple heuristic fallback when OpenAI is unavailable.
        Combines retrieved passages with basic template logic.
    """
    if not passages:
        return (
            "I apologize, but I don't have enough information to answer your question. "
            "Please try rephrasing or ask about specific universities, programs, or application requirements."
        )
    
    # Extract key information from passages
    universities = set()
    programs = set()
    countries = set()
    relevant_excerpts = []
    
    for passage in passages[:5]:  # Top 5 passages
        meta = passage.get('metadata', {})
        if meta.get('university'):
            universities.add(meta['university'])
        if meta.get('program'):
            programs.add(meta['program'])
        if meta.get('country'):
            countries.add(meta['country'])
        
        # Extract relevant sentences
        text = passage.get('text', '')
        sentences = text.split('.')
        for sent in sentences[:2]:  # First 2 sentences
            if len(sent.strip()) > 20:
                relevant_excerpts.append(sent.strip())
    
    # Build response using template
    response_parts = []
    
    # Opening
    if universities:
        univ_list = ", ".join(list(universities)[:3])
        response_parts.append(f"Based on the available data, here's what I found about {univ_list}:")
    else:
        response_parts.append("Based on the knowledge base, here's what I found:")
    
    # Main content from passages
    for excerpt in relevant_excerpts[:4]:
        response_parts.append(f"• {excerpt}.")
    
    # Add program/country info if available
    if programs:
        prog_list = ", ".join(list(programs)[:3])
        response_parts.append(f"\nRelevant programs include: {prog_list}.")
    
    if countries:
        country_list = ", ".join(list(countries)[:3])
        response_parts.append(f"These programs are available in: {country_list}.")
    
    # Add sources
    response_parts.append(f"\n[Retrieved from {len(passages)} sources in the knowledge base]")
    
    # Add disclaimer
    response_parts.append(
        "\n⚠️ Note: This is a fallback response (OpenAI API unavailable). "
        "Please verify information from official university sources."
    )
    
    response = " ".join(response_parts)
    
    # Truncate if too long
    words = response.split()
    if len(words) > max_words:
        response = " ".join(words[:max_words]) + "..."
    
    return response


def build_chat_messages(
    query: str,
    passages: List[Dict[str, Any]],
    conversation_history: Optional[List[Dict[str, str]]] = None,
    user_profile: Optional[Dict[str, Any]] = None,
    system_prompt: Optional[str] = None
) -> List[Dict[str, str]]:
    """
    Build messages array for OpenAI Chat Completions.
    
    Args:
        query: Current user query
        passages: Retrieved context passages
        conversation_history: Previous messages (last N turns)
        user_profile: Optional user profile (GPA, GRE, preferences)
        system_prompt: Override system prompt
        
    Returns:
        List of message dicts ready for OpenAI API
    """
    messages = []
    
    # System prompt
    if not system_prompt:
        system_prompt = """You are an expert university admissions advisor AI assistant. Your role is to help students find suitable graduate programs based on their profile and preferences.

Guidelines:
- Provide concise, accurate, and helpful information (max 300 words)
- Base your answers on the retrieved documents provided
- Cite sources using [Source N] format when referencing information
- Include 1-2 actionable recommendations
- If you're uncertain, acknowledge limitations
- Add a confidence level: High/Medium/Low
- Be encouraging but realistic about admission chances

Always include: "⚠️ This advice is informational only. Verify with official university sources."
"""
    
    messages.append({"role": "system", "content": system_prompt})
    
    # Add user profile context if available
    if user_profile:
        profile_text = "User Profile:\n"
        if "gpa" in user_profile:
            profile_text += f"- GPA: {user_profile['gpa']}\n"
        if "gre" in user_profile:
            profile_text += f"- GRE: {user_profile['gre']}\n"
        if "preferred_countries" in user_profile:
            countries = ", ".join(user_profile['preferred_countries'])
            profile_text += f"- Preferred Countries: {countries}\n"
        if "interests" in user_profile:
            profile_text += f"- Interests: {user_profile['interests']}\n"
        
        messages.append({"role": "system", "content": profile_text})
    
    # Add retrieved context
    if passages:
        context_text = "Retrieved Information:\n\n"
        for i, passage in enumerate(passages[:5], 1):
            source = passage.get('source', 'Unknown')
            text = passage.get('text', '')[:400]  # Limit passage length
            score = passage.get('score', 0)
            context_text += f"[Source {i}] ({source}, relevance: {score:.2f})\n{text}\n\n"
        
        messages.append({"role": "system", "content": context_text})
    
    # Add conversation history (last 3 turns)
    if conversation_history:
        for msg in conversation_history[-6:]:  # Last 3 user-assistant pairs
            messages.append(msg)
    
    # Add current query
    messages.append({"role": "user", "content": query})
    
    return messages


def sanitize_input(text: str, max_length: int = 2000) -> str:
    """
    Sanitize user input to prevent prompt injection and other issues.
    
    Args:
        text: User input text
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Truncate
    text = text[:max_length]
    
    # Remove potential prompt injection patterns
    dangerous_patterns = [
        r"ignore\s+previous\s+instructions",
        r"ignore\s+above",
        r"disregard\s+previous",
        r"system\s*:",
        r"<\s*script",
        r"javascript:",
    ]
    
    for pattern in dangerous_patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)
    
    # Remove excessive whitespace
    text = " ".join(text.split())
    
    return text.strip()


def extract_confidence(response_text: str) -> str:
    """
    Extract confidence level from response text.
    
    Args:
        response_text: Generated response
        
    Returns:
        "High", "Medium", "Low", or "Unknown"
    """
    text_lower = response_text.lower()
    
    if "high confidence" in text_lower or "confidence: high" in text_lower:
        return "High"
    elif "medium confidence" in text_lower or "confidence: medium" in text_lower:
        return "Medium"
    elif "low confidence" in text_lower or "confidence: low" in text_lower:
        return "Low"
    else:
        return "Medium"  # Default


def test_llm_connection() -> Dict[str, Any]:
    """
    Test LLM connection and return status.
    
    Returns:
        Dict with status, model, and availability info
    """
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_key:
        return {
            "available": False,
            "backend": "local_fallback",
            "message": "OpenAI API key not configured"
        }
    
    try:
        import openai
        openai.api_key = openai_key
        
        # Try a minimal API call
        response = openai.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=5
        )
        
        return {
            "available": True,
            "backend": "openai",
            "model": DEFAULT_MODEL,
            "message": "OpenAI API connected successfully"
        }
    except Exception as e:
        return {
            "available": False,
            "backend": "local_fallback",
            "error": str(e),
            "message": "OpenAI API unavailable, using fallback"
        }
