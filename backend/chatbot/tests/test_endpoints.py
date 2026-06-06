"""
Integration Tests for Chat API Endpoints

Tests all chat endpoints using FastAPI TestClient.
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from backend.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test API root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


def test_health_endpoint():
    """Test main health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data


def test_chat_health_endpoint():
    """Test chatbot health endpoint."""
    response = client.get("/chat/health")
    assert response.status_code == 200
    data = response.json()
    assert "overall" in data
    assert "components" in data


def test_chat_api_info():
    """Test chat API info endpoint."""
    response = client.get("/chat/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "endpoints" in data


def test_create_session():
    """Test session creation endpoint."""
    response = client.post(
        "/chat/start",
        json={
            "user_id": "test_user",
            "user_profile": {
                "gpa": 3.5,
                "gre": 315
            }
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert "session_id" in data
    assert "message" in data
    assert data["session_id"]  # Not empty
    
    return data["session_id"]


def test_create_session_minimal():
    """Test session creation with minimal data."""
    response = client.post("/chat/start", json={})
    
    assert response.status_code == 201
    data = response.json()
    assert "session_id" in data


@pytest.mark.skipif(True, reason="Requires knowledge base to be built")
def test_send_message():
    """Test sending a message (requires index)."""
    # Create session
    session_response = client.post("/chat/start", json={})
    session_id = session_response.json()["session_id"]
    
    # Send message
    response = client.post(
        "/chat/message",
        json={
            "session_id": session_id,
            "message": "Tell me about MIT"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "reply" in data
    assert "sources" in data
    assert "confidence" in data
    assert "session_id" in data
    assert isinstance(data["sources"], list)


def test_send_empty_message():
    """Test sending empty message returns error."""
    # Create session
    session_response = client.post("/chat/start", json={})
    session_id = session_response.json()["session_id"]
    
    # Send empty message
    response = client.post(
        "/chat/message",
        json={
            "session_id": session_id,
            "message": ""
        }
    )
    
    assert response.status_code == 400


def test_reset_session():
    """Test session reset."""
    # Create session
    session_response = client.post("/chat/start", json={})
    session_id = session_response.json()["session_id"]
    
    # Reset session
    response = client.post(
        "/chat/reset",
        json={"session_id": session_id}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id


def test_get_history():
    """Test getting conversation history."""
    # Create session
    session_response = client.post("/chat/start", json={})
    session_id = session_response.json()["session_id"]
    
    # Get history
    response = client.get(f"/chat/history/{session_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "messages" in data
    assert "session_info" in data
    assert isinstance(data["messages"], list)


def test_get_history_invalid_session():
    """Test getting history for invalid session."""
    response = client.get("/chat/history/invalid-session-id")
    
    assert response.status_code == 404


def test_delete_session():
    """Test deleting a session."""
    # Create session
    session_response = client.post("/chat/start", json={})
    session_id = session_response.json()["session_id"]
    
    # Delete session
    response = client.delete(f"/chat/session/{session_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


def test_full_conversation_flow():
    """Test complete conversation flow."""
    # 1. Create session
    session_response = client.post(
        "/chat/start",
        json={
            "user_id": "test_flow_user",
            "user_profile": {"gpa": 3.8}
        }
    )
    assert session_response.status_code == 201
    session_id = session_response.json()["session_id"]
    
    # 2. Get initial history (should be empty)
    history_response = client.get(f"/chat/history/{session_id}")
    assert history_response.status_code == 200
    assert len(history_response.json()["messages"]) == 0
    
    # 3. Reset (should work even with empty history)
    reset_response = client.post(
        "/chat/reset",
        json={"session_id": session_id}
    )
    assert reset_response.status_code == 200
    
    # 4. Delete session
    delete_response = client.delete(f"/chat/session/{session_id}")
    assert delete_response.status_code == 200
    
    # 5. Try to get history of deleted session (should fail)
    history_response_2 = client.get(f"/chat/history/{session_id}")
    assert history_response_2.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
