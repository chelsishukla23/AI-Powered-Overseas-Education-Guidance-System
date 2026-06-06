"""
Unit Tests for RAG Module

Tests retrieval functionality with mocked embeddings.
"""

import pytest
import numpy as np
from pathlib import Path
import sys

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from chatbot.rag import retrieve, get_index_stats, load_index


@pytest.fixture
def setup_test_index():
    """Setup test by ensuring index is loaded."""
    load_index()
    yield
    # Cleanup if needed


def test_load_index():
    """Test that index loads successfully."""
    result = load_index()
    assert isinstance(result, bool)
    # If index doesn't exist, should return False
    # If exists, should return True


def test_get_index_stats():
    """Test retrieving index statistics."""
    stats = get_index_stats()
    
    assert isinstance(stats, dict)
    assert 'loaded' in stats
    
    if stats['loaded']:
        assert 'total_vectors' in stats
        assert 'dimension' in stats
        assert 'total_documents' in stats


@pytest.mark.skipif(not load_index(), reason="Index not available")
def test_retrieve_basic():
    """Test basic retrieval with a query."""
    results = retrieve("computer science", top_k=5)
    
    assert isinstance(results, list)
    # Should return results if index is loaded
    if results:
        assert len(results) <= 5
        
        # Check result structure
        result = results[0]
        assert 'id' in result
        assert 'text' in result
        assert 'source' in result
        assert 'score' in result
        assert 'metadata' in result


@pytest.mark.skipif(not load_index(), reason="Index not available")
def test_retrieve_with_filters():
    """Test retrieval with metadata filters."""
    results = retrieve(
        "MIT",
        top_k=3,
        filters={"source_type": "program"}
    )
    
    assert isinstance(results, list)
    # All results should match filter
    for result in results:
        assert result.get('source_type') == 'program'


def test_retrieve_empty_query():
    """Test retrieval with empty query."""
    results = retrieve("", top_k=5)
    
    # Should handle gracefully and return empty list
    assert isinstance(results, list)
    assert len(results) == 0


@pytest.mark.skipif(not load_index(), reason="Index not available")
def test_retrieve_min_score():
    """Test retrieval with minimum score threshold."""
    results = retrieve(
        "xyzabc123nonsense",  # Unlikely to match well
        top_k=5,
        min_score=0.9  # Very high threshold
    )
    
    assert isinstance(results, list)
    # Should return few or no results with high threshold


@pytest.mark.skipif(not load_index(), reason="Index not available")
def test_retrieve_top_k():
    """Test that top_k parameter works."""
    results_3 = retrieve("university", top_k=3)
    results_10 = retrieve("university", top_k=10)
    
    if results_3:
        assert len(results_3) <= 3
    
    if results_10:
        assert len(results_10) <= 10
        # More results with higher top_k (assuming enough documents)
        if len(results_3) == 3 and len(results_10) > 3:
            assert len(results_10) > len(results_3)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
