"""
Text Embedding Utilities

Provides unified interface for text embeddings with OpenAI or sentence-transformers fallback.

Usage:
    # Single embedding
    vector = get_embedding("Hello world")
    
    # Batch embeddings
    vectors = batch_embeddings(["text1", "text2", "text3"])
    
Environment Variables:
    OPENAI_API_KEY: If set, uses OpenAI embeddings (text-embedding-3-small)
    EMBED_MODEL: Override embedding model (default: all-MiniLM-L6-v2 for local)
"""

import os
# CRITICAL: Disable TensorFlow backend before ANY imports to avoid backend errors
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TF warnings
os.environ['TRANSFORMERS_NO_TF'] = '1'  # Disable TensorFlow backend
os.environ['TOKENIZERS_PARALLELISM'] = 'false'  # Avoid tokenizer warnings
os.environ['TRANSFORMERS_OFFLINE'] = '0'

import logging
from typing import List, Union
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

# Global state for model caching
_embedding_model = None
_embedding_type = None


def _initialize_embedding_model():
    """Initialize the embedding model based on available configuration."""
    global _embedding_model, _embedding_type
    
    if _embedding_model is not None:
        return
    
    # Force use of PyTorch backend to avoid TensorFlow issues
    os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(Path.home() / '.cache' / 'sentence_transformers')
    
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if openai_key:
        # Use OpenAI embeddings
        try:
            import openai
            openai.api_key = openai_key
            _embedding_type = "openai"
            _embedding_model = "text-embedding-3-small"  # Fast and cheap
            logger.info("✅ Initialized OpenAI embeddings (text-embedding-3-small)")
        except ImportError:
            logger.warning("⚠️ OpenAI package not installed, falling back to local embeddings")
            openai_key = None
    
    if not openai_key:
        # Fallback to sentence-transformers with PyTorch
        import torch
        # Force PyTorch backend
        torch.set_num_threads(1)  # Avoid threading issues
        
        model_name = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        try:
            from sentence_transformers import SentenceTransformer
            # Load model with device='cpu' to ensure PyTorch backend
            logger.info(f"🔄 Loading embedding model: {model_name}")
            _embedding_model = SentenceTransformer(
                model_name,
                device='cpu'
            )
            _embedding_type = "local"
            logger.info(f"✅ Initialized local embeddings ({model_name})")
        except Exception as e:
            # If there's an issue with the model, try a well-known working fallback
            logger.warning(f"⚠️ Error loading {model_name}: {e}")
            try:
                from sentence_transformers import SentenceTransformer
                fallback_model = "sentence-transformers/paraphrase-MiniLM-L6-v2"
                logger.info(f"🔄 Trying fallback model: {fallback_model}")
                _embedding_model = SentenceTransformer(fallback_model, device='cpu')
                _embedding_type = "local"
                logger.info(f"✅ Initialized local embeddings ({fallback_model})")
            except ImportError:
                logger.error("❌ sentence-transformers not installed! Run: pip install sentence-transformers")
                raise ImportError("No embedding backend available. Install openai or sentence-transformers.")
            except Exception as e2:
                logger.error(f"❌ Failed to load fallback model: {e2}")
                raise


def get_embedding(text: str, normalize: bool = True) -> np.ndarray:
    """
    Get embedding vector for a single text string.
    
    Args:
        text: Input text to embed
        normalize: Whether to L2-normalize the vector (recommended for cosine similarity)
        
    Returns:
        numpy array of embedding vector
        
    Example:
        >>> vec = get_embedding("Stanford University offers great programs")
        >>> vec.shape
        (384,)  # or (1536,) for OpenAI
    """
    _initialize_embedding_model()
    
    if not text or not text.strip():
        logger.warning("Empty text provided for embedding")
        return np.zeros(384 if _embedding_type == "local" else 1536)
    
    try:
        if _embedding_type == "openai":
            import openai
            response = openai.embeddings.create(
                model=_embedding_model,
                input=text.strip()
            )
            vector = np.array(response.data[0].embedding, dtype=np.float32)
        else:
            # Local sentence-transformers
            vector = _embedding_model.encode(
                text.strip(),
                convert_to_numpy=True,
                show_progress_bar=False
            )
        
        # Normalize for cosine similarity
        if normalize:
            norm = np.linalg.norm(vector)
            if norm > 0:
                vector = vector / norm
        
        return vector
        
    except Exception as e:
        logger.error(f"❌ Embedding error: {e}")
        # Return zero vector as fallback
        return np.zeros(384 if _embedding_type == "local" else 1536)


def batch_embeddings(texts: List[str], normalize: bool = True, batch_size: int = 32) -> np.ndarray:
    """
    Get embeddings for multiple texts efficiently.
    
    Args:
        texts: List of text strings
        normalize: Whether to L2-normalize vectors
        batch_size: Batch size for processing (local only)
        
    Returns:
        numpy array of shape (len(texts), embedding_dim)
        
    Example:
        >>> texts = ["MIT", "Stanford", "Harvard"]
        >>> vecs = batch_embeddings(texts)
        >>> vecs.shape
        (3, 384)
    """
    _initialize_embedding_model()
    
    if not texts:
        return np.array([])
    
    # Filter empty texts
    valid_texts = [t.strip() if t and t.strip() else "" for t in texts]
    
    try:
        if _embedding_type == "openai":
            import openai
            # OpenAI API supports batch embeddings
            response = openai.embeddings.create(
                model=_embedding_model,
                input=valid_texts
            )
            vectors = np.array([item.embedding for item in response.data], dtype=np.float32)
        else:
            # Local sentence-transformers with batching
            vectors = _embedding_model.encode(
                valid_texts,
                batch_size=batch_size,
                convert_to_numpy=True,
                show_progress_bar=len(texts) > 100
            )
        
        # Normalize
        if normalize:
            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            norms[norms == 0] = 1  # Avoid division by zero
            vectors = vectors / norms
        
        return vectors
        
    except Exception as e:
        logger.error(f"❌ Batch embedding error: {e}")
        # Return zero vectors
        dim = 384 if _embedding_type == "local" else 1536
        return np.zeros((len(texts), dim), dtype=np.float32)


def get_embedding_dimension() -> int:
    """
    Get the dimension of embedding vectors.
    
    Returns:
        Embedding dimension (384 for MiniLM, 1536 for OpenAI)
    """
    _initialize_embedding_model()
    return 1536 if _embedding_type == "openai" else 384


def get_embedding_info() -> dict:
    """
    Get information about the current embedding configuration.
    
    Returns:
        Dict with type, model, and dimension
    """
    _initialize_embedding_model()
    return {
        "type": _embedding_type,
        "model": _embedding_model if _embedding_type == "openai" else _embedding_model.__class__.__name__,
        "dimension": get_embedding_dimension(),
        "backend": "OpenAI API" if _embedding_type == "openai" else "sentence-transformers"
    }


# Simple cache for repeated queries (LRU with max 100 items)
_embedding_cache = {}
_cache_max_size = 100


def get_embedding_cached(text: str, normalize: bool = True) -> np.ndarray:
    """
    Get embedding with simple caching for repeated queries.
    
    Args:
        text: Input text
        normalize: Whether to normalize
        
    Returns:
        Cached or newly computed embedding vector
    """
    global _embedding_cache
    
    cache_key = f"{text[:200]}_{normalize}"  # Truncate long texts for key
    
    if cache_key in _embedding_cache:
        return _embedding_cache[cache_key]
    
    vector = get_embedding(text, normalize=normalize)
    
    # Simple LRU: remove oldest if cache full
    if len(_embedding_cache) >= _cache_max_size:
        _embedding_cache.pop(next(iter(_embedding_cache)))
    
    _embedding_cache[cache_key] = vector
    return vector
