"""
Retrieval-Augmented Generation (RAG) Module

Provides semantic search over the knowledge base using FAISS vector store.

Key Functions:
- retrieve(query, top_k=5): Find most relevant passages
- load_index(): Load FAISS index and metadata
- rerank_results(): Optional reranking by relevance

Usage:
    results = retrieve("Which universities in Canada accept 7.8 GPA?", top_k=5)
    for result in results:
        print(f"{result['source']}: {result['text'][:100]}")
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

# Global state for index
_faiss_index = None
_index_metadata = None
_index_dimension = None

# Path to index files
INDEX_DIR = Path(__file__).parent / "index"
FAISS_INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.json"


def load_index(force_reload: bool = False) -> bool:
    """
    Load FAISS index and metadata from disk.
    
    Args:
        force_reload: Force reload even if already loaded
        
    Returns:
        True if successful, False otherwise
        
    Note:
        Run knowledge_builder.py first to create the index
    """
    global _faiss_index, _index_metadata, _index_dimension
    
    if _faiss_index is not None and not force_reload:
        return True
    
    try:
        import faiss
        
        # Check if index exists
        if not FAISS_INDEX_PATH.exists():
            logger.error(f"❌ FAISS index not found at {FAISS_INDEX_PATH}")
            logger.error("⚠️ Run: python backend/chatbot/knowledge_builder.py --build")
            return False
        
        if not METADATA_PATH.exists():
            logger.error(f"❌ Metadata not found at {METADATA_PATH}")
            return False
        
        # Load FAISS index
        _faiss_index = faiss.read_index(str(FAISS_INDEX_PATH))
        _index_dimension = _faiss_index.d
        logger.info(f"✅ Loaded FAISS index: {_faiss_index.ntotal} vectors, dim={_index_dimension}")
        
        # Load metadata
        with open(METADATA_PATH, 'r', encoding='utf-8') as f:
            _index_metadata = json.load(f)
        logger.info(f"✅ Loaded metadata: {len(_index_metadata)} entries")
        
        return True
        
    except ImportError:
        logger.error("❌ faiss-cpu not installed! Run: pip install faiss-cpu")
        return False
    except Exception as e:
        logger.error(f"❌ Error loading index: {e}")
        return False


def retrieve(
    query: str,
    top_k: int = 5,
    filters: Optional[Dict[str, Any]] = None,
    min_score: float = 0.0
) -> List[Dict[str, Any]]:
    """
    Retrieve most relevant passages for a query.
    
    Args:
        query: User query text
        top_k: Number of results to return
        filters: Optional filters (e.g., {"source_type": "program"})
        min_score: Minimum similarity score threshold (0.0-1.0)
        
    Returns:
        List of dicts with keys: id, text, source, score, metadata
        
    Example:
        >>> results = retrieve("MIT computer science", top_k=3)
        >>> results[0]['text']
        'MIT offers a top-ranked Computer Science program...'
    """
    # Ensure index is loaded
    if not load_index():
        logger.warning("⚠️ Index not available, returning empty results")
        return []
    
    if not query or not query.strip():
        logger.warning("⚠️ Empty query provided")
        return []
    
    try:
        # Import embedding function
        from .embeddings import get_embedding
        
        # Encode query
        query_vector = get_embedding(query, normalize=True)
        query_vector = query_vector.reshape(1, -1).astype('float32')
        
        # Search FAISS index
        # FAISS returns distances (for inner product, higher is better)
        scores, indices = _faiss_index.search(query_vector, top_k * 2)  # Get extra for filtering
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:  # Invalid index
                continue
            
            if idx >= len(_index_metadata):
                logger.warning(f"⚠️ Index {idx} out of bounds")
                continue
            
            meta = _index_metadata[idx]
            
            # Apply filters if provided
            if filters:
                skip = False
                for key, value in filters.items():
                    if key in meta and meta[key] != value:
                        skip = True
                        break
                if skip:
                    continue
            
            # Check minimum score
            if score < min_score:
                continue
            
            results.append({
                "id": meta.get("id", str(idx)),
                "text": meta.get("text", ""),
                "source": meta.get("source", "Unknown"),
                "source_type": meta.get("source_type", "unknown"),
                "score": float(score),
                "metadata": {
                    "university": meta.get("university", ""),
                    "program": meta.get("program", ""),
                    "country": meta.get("country", ""),
                    "url": meta.get("url", ""),
                    "program_id": meta.get("program_id", ""),
                }
            })
            
            if len(results) >= top_k:
                break
        
        logger.info(f"🔍 Retrieved {len(results)} results for query: '{query[:50]}...'")
        return results
        
    except Exception as e:
        logger.error(f"❌ Retrieval error: {e}")
        return []


def retrieve_by_filters(
    filters: Dict[str, Any],
    top_k: int = 10
) -> List[Dict[str, Any]]:
    """
    Retrieve documents by metadata filters without query.
    
    Args:
        filters: Filter criteria (e.g., {"country": "USA", "source_type": "program"})
        top_k: Maximum results
        
    Returns:
        List of matching documents
    """
    if not load_index():
        return []
    
    results = []
    for idx, meta in enumerate(_index_metadata):
        # Check all filters
        match = True
        for key, value in filters.items():
            if key not in meta or meta[key] != value:
                match = False
                break
        
        if match:
            results.append({
                "id": meta.get("id", str(idx)),
                "text": meta.get("text", ""),
                "source": meta.get("source", "Unknown"),
                "source_type": meta.get("source_type", "unknown"),
                "score": 1.0,  # Perfect match
                "metadata": {
                    "university": meta.get("university", ""),
                    "program": meta.get("program", ""),
                    "country": meta.get("country", ""),
                    "url": meta.get("url", ""),
                    "program_id": meta.get("program_id", ""),
                }
            })
            
            if len(results) >= top_k:
                break
    
    return results


def rerank_results(
    query: str,
    results: List[Dict[str, Any]],
    method: str = "bm25"
) -> List[Dict[str, Any]]:
    """
    Rerank results using additional scoring (optional enhancement).
    
    Args:
        query: Original query
        results: Initial retrieval results
        method: Reranking method ("bm25", "cross-encoder")
        
    Returns:
        Reranked results
        
    Note:
        Currently returns results as-is. Can be enhanced with BM25 or cross-encoders.
    """
    # Simple keyword boosting for now
    query_terms = set(query.lower().split())
    
    for result in results:
        text_terms = set(result['text'].lower().split())
        overlap = len(query_terms & text_terms)
        # Boost score by keyword overlap
        result['score'] = result['score'] * (1 + 0.1 * overlap)
    
    # Sort by adjusted score
    results.sort(key=lambda x: x['score'], reverse=True)
    
    return results


def get_index_stats() -> Dict[str, Any]:
    """
    Get statistics about the loaded index.
    
    Returns:
        Dict with index statistics
    """
    if not load_index():
        return {
            "loaded": False,
            "error": "Index not loaded"
        }
    
    source_types = {}
    for meta in _index_metadata:
        st = meta.get("source_type", "unknown")
        source_types[st] = source_types.get(st, 0) + 1
    
    return {
        "loaded": True,
        "total_vectors": _faiss_index.ntotal if _faiss_index else 0,
        "dimension": _index_dimension,
        "total_documents": len(_index_metadata),
        "source_types": source_types,
        "index_path": str(FAISS_INDEX_PATH)
    }


def search_hybrid(
    query: str,
    top_k: int = 5,
    semantic_weight: float = 0.7,
    keyword_weight: float = 0.3
) -> List[Dict[str, Any]]:
    """
    Hybrid search combining semantic and keyword matching.
    
    Args:
        query: User query
        top_k: Number of results
        semantic_weight: Weight for semantic similarity (0-1)
        keyword_weight: Weight for keyword matching (0-1)
        
    Returns:
        Combined and ranked results
    """
    # Get semantic results
    semantic_results = retrieve(query, top_k=top_k * 2)
    
    # Simple keyword scoring
    query_terms = set(query.lower().split())
    
    for result in semantic_results:
        text_terms = set(result['text'].lower().split())
        keyword_score = len(query_terms & text_terms) / max(len(query_terms), 1)
        
        # Combine scores
        result['semantic_score'] = result['score']
        result['keyword_score'] = keyword_score
        result['score'] = (
            semantic_weight * result['semantic_score'] +
            keyword_weight * keyword_score
        )
    
    # Sort and return top_k
    semantic_results.sort(key=lambda x: x['score'], reverse=True)
    return semantic_results[:top_k]


# Initialize on module load
logger.info("🔧 RAG module initialized. Call load_index() to load knowledge base.")
