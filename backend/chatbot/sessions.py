"""
Session Management Module

Handles conversation sessions with persistence and TTL.

Features:
- Create and manage chat sessions
- Store conversation history with limits
- Session persistence to disk
- TTL-based cleanup
- Thread-safe operations

Usage:
    session_id = create_session(user_id="user123")
    append_message(session_id, "user", "Hello")
    append_message(session_id, "assistant", "Hi there!")
    history = get_history(session_id)
"""

import json
import time
import uuid
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime, timedelta
import threading

logger = logging.getLogger(__name__)

# Configuration
SESSIONS_DIR = Path(__file__).parent / "sessions"
SESSIONS_DIR.mkdir(exist_ok=True)

MAX_HISTORY_LENGTH = 20  # Maximum messages per session (10 user + 10 assistant pairs)
SESSION_TTL = 3600  # Session time-to-live in seconds (1 hour)
CLEANUP_INTERVAL = 300  # Cleanup check every 5 minutes

# In-memory session cache
_sessions_cache: Dict[str, Dict[str, Any]] = {}
_cache_lock = threading.Lock()


def create_session(
    user_id: Optional[str] = None,
    user_profile: Optional[Dict[str, Any]] = None
) -> str:
    """
    Create a new chat session.
    
    Args:
        user_id: Optional user identifier
        user_profile: Optional user profile data (GPA, GRE, preferences)
        
    Returns:
        session_id (UUID string)
        
    Example:
        >>> session_id = create_session(user_id="user123")
        >>> print(session_id)
        'a1b2c3d4-...'
    """
    session_id = str(uuid.uuid4())
    
    session_data = {
        "session_id": session_id,
        "user_id": user_id,
        "user_profile": user_profile or {},
        "messages": [],
        "created_at": time.time(),
        "last_activity": time.time(),
        "metadata": {}
    }
    
    # Store in cache
    with _cache_lock:
        _sessions_cache[session_id] = session_data
    
    # Persist to disk
    _save_session(session_id, session_data)
    
    logger.info(f"✅ Created session: {session_id} (user: {user_id})")
    return session_id


def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Get session data by ID.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Session data dict or None if not found/expired
    """
    # Check cache first
    with _cache_lock:
        if session_id in _sessions_cache:
            session = _sessions_cache[session_id]
            
            # Check if expired
            if time.time() - session['last_activity'] > SESSION_TTL:
                logger.info(f"⚠️ Session expired: {session_id}")
                del _sessions_cache[session_id]
                _delete_session_file(session_id)
                return None
            
            return session
    
    # Try loading from disk
    session = _load_session(session_id)
    if session:
        # Check expiry
        if time.time() - session['last_activity'] > SESSION_TTL:
            logger.info(f"⚠️ Session expired: {session_id}")
            _delete_session_file(session_id)
            return None
        
        # Add to cache
        with _cache_lock:
            _sessions_cache[session_id] = session
        
        return session
    
    return None


def append_message(
    session_id: str,
    role: str,
    content: str,
    metadata: Optional[Dict[str, Any]] = None
) -> bool:
    """
    Append a message to session history.
    
    Args:
        session_id: Session identifier
        role: Message role ("user" or "assistant")
        content: Message content
        metadata: Optional metadata (sources, confidence, etc.)
        
    Returns:
        True if successful, False otherwise
    """
    session = get_session(session_id)
    if not session:
        logger.warning(f"⚠️ Session not found: {session_id}")
        return False
    
    message = {
        "role": role,
        "content": content,
        "timestamp": time.time(),
        "metadata": metadata or {}
    }
    
    session['messages'].append(message)
    session['last_activity'] = time.time()
    
    # Trim history if too long (keep most recent)
    if len(session['messages']) > MAX_HISTORY_LENGTH:
        session['messages'] = session['messages'][-MAX_HISTORY_LENGTH:]
    
    # Update cache and persist
    with _cache_lock:
        _sessions_cache[session_id] = session
    
    _save_session(session_id, session)
    
    return True


def get_history(
    session_id: str,
    limit: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Get conversation history for a session.
    
    Args:
        session_id: Session identifier
        limit: Maximum number of messages to return (most recent)
        
    Returns:
        List of message dicts with role, content, timestamp
    """
    session = get_session(session_id)
    if not session:
        return []
    
    messages = session['messages']
    
    if limit:
        messages = messages[-limit:]
    
    return messages


def get_chat_context(
    session_id: str,
    max_turns: int = 3
) -> List[Dict[str, str]]:
    """
    Get recent chat context for LLM (last N user-assistant pairs).
    
    Args:
        session_id: Session identifier
        max_turns: Maximum conversation turns to include
        
    Returns:
        List of dicts with 'role' and 'content' for LLM
    """
    messages = get_history(session_id)
    
    # Get last max_turns * 2 messages (user + assistant pairs)
    context = []
    for msg in messages[-(max_turns * 2):]:
        context.append({
            "role": msg['role'],
            "content": msg['content']
        })
    
    return context


def reset_session(session_id: str) -> bool:
    """
    Reset conversation history for a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        True if successful, False otherwise
    """
    session = get_session(session_id)
    if not session:
        logger.warning(f"⚠️ Session not found: {session_id}")
        return False
    
    session['messages'] = []
    session['last_activity'] = time.time()
    
    with _cache_lock:
        _sessions_cache[session_id] = session
    
    _save_session(session_id, session)
    
    logger.info(f"🔄 Reset session: {session_id}")
    return True


def delete_session(session_id: str) -> bool:
    """
    Delete a session completely.
    
    Args:
        session_id: Session identifier
        
    Returns:
        True if successful, False otherwise
    """
    with _cache_lock:
        if session_id in _sessions_cache:
            del _sessions_cache[session_id]
    
    _delete_session_file(session_id)
    
    logger.info(f"🗑️ Deleted session: {session_id}")
    return True


def get_session_info(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Get session metadata without full history.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Dict with session info (no messages)
    """
    session = get_session(session_id)
    if not session:
        return None
    
    return {
        "session_id": session['session_id'],
        "user_id": session.get('user_id'),
        "created_at": session['created_at'],
        "last_activity": session['last_activity'],
        "message_count": len(session['messages']),
        "user_profile": session.get('user_profile', {})
    }


def update_user_profile(
    session_id: str,
    profile: Dict[str, Any]
) -> bool:
    """
    Update user profile for a session.
    
    Args:
        session_id: Session identifier
        profile: Profile data to merge
        
    Returns:
        True if successful
    """
    session = get_session(session_id)
    if not session:
        return False
    
    session['user_profile'].update(profile)
    session['last_activity'] = time.time()
    
    with _cache_lock:
        _sessions_cache[session_id] = session
    
    _save_session(session_id, session)
    
    return True


# Persistence helpers

def _get_session_path(session_id: str) -> Path:
    """Get file path for session."""
    return SESSIONS_DIR / f"{session_id}.json"


def _save_session(session_id: str, session_data: Dict[str, Any]) -> None:
    """Save session to disk."""
    try:
        path = _get_session_path(session_id)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2)
    except Exception as e:
        logger.error(f"❌ Error saving session {session_id}: {e}")


def _load_session(session_id: str) -> Optional[Dict[str, Any]]:
    """Load session from disk."""
    try:
        path = _get_session_path(session_id)
        if not path.exists():
            return None
        
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"❌ Error loading session {session_id}: {e}")
        return None


def _delete_session_file(session_id: str) -> None:
    """Delete session file from disk."""
    try:
        path = _get_session_path(session_id)
        if path.exists():
            path.unlink()
    except Exception as e:
        logger.error(f"❌ Error deleting session file {session_id}: {e}")


# Cleanup expired sessions

def cleanup_expired_sessions() -> int:
    """
    Remove expired sessions from cache and disk.
    
    Returns:
        Number of sessions cleaned up
    """
    count = 0
    current_time = time.time()
    
    # Cleanup cache
    with _cache_lock:
        expired = [
            sid for sid, session in _sessions_cache.items()
            if current_time - session['last_activity'] > SESSION_TTL
        ]
        
        for sid in expired:
            del _sessions_cache[sid]
            _delete_session_file(sid)
            count += 1
    
    # Cleanup disk (check all files)
    try:
        for path in SESSIONS_DIR.glob("*.json"):
            try:
                with open(path, 'r') as f:
                    session = json.load(f)
                
                if current_time - session.get('last_activity', 0) > SESSION_TTL:
                    path.unlink()
                    count += 1
            except:
                pass
    except Exception as e:
        logger.error(f"❌ Error during cleanup: {e}")
    
    if count > 0:
        logger.info(f"🧹 Cleaned up {count} expired sessions")
    
    return count


def get_all_sessions() -> List[Dict[str, Any]]:
    """
    Get info for all active sessions.
    
    Returns:
        List of session info dicts
    """
    sessions = []
    
    # Get from cache
    with _cache_lock:
        for session_id in list(_sessions_cache.keys()):
            info = get_session_info(session_id)
            if info:
                sessions.append(info)
    
    return sessions


# Background cleanup thread (optional)
_cleanup_thread = None
_cleanup_running = False


def start_cleanup_thread():
    """Start background thread for periodic cleanup."""
    global _cleanup_thread, _cleanup_running
    
    if _cleanup_running:
        return
    
    _cleanup_running = True
    
    def cleanup_loop():
        while _cleanup_running:
            time.sleep(CLEANUP_INTERVAL)
            cleanup_expired_sessions()
    
    _cleanup_thread = threading.Thread(target=cleanup_loop, daemon=True)
    _cleanup_thread.start()
    logger.info("🧹 Started session cleanup thread")


def stop_cleanup_thread():
    """Stop background cleanup thread."""
    global _cleanup_running
    _cleanup_running = False
    logger.info("🛑 Stopped session cleanup thread")


# Initialize
logger.info(f"💾 Session storage: {SESSIONS_DIR}")
