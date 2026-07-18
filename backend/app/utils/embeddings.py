import os
import logging
import numpy as np
from typing import List
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("airguardian.embeddings")

# Flags and Clients
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

_local_model = None

class MockSentenceTransformer:
    """Deterministic mock embedding model if PyTorch DLLs are blocked on Windows."""
    def encode(self, text_input):
        if isinstance(text_input, list):
            return [self._encode_single(t) for t in text_input]
        return self._encode_single(text_input)

    def _encode_single(self, text: str) -> list:
        import hashlib
        import random
        # Create deterministic hash seed
        seed_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()
        seed = int(seed_hash[:8], 16)
        
        # Seed python random for reproducibility
        rnd = random.Random(seed)
        # Generate 768 dimension normalized vector
        vec = [rnd.normalvariate(0.0, 0.5) for _ in range(768)]
        # Normalize vector
        magnitude = sum(x*x for x in vec) ** 0.5
        if magnitude > 0:
            vec = [x / magnitude for x in vec]
        return vec

def get_local_model():
    """Lazy load sentence transformers to avoid slow startup. Falls back to Mock if blocked."""
    global _local_model
    if _local_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            # 'all-distilroberta-v1' outputs 768 dimensions
            logger.info("Loading local sentence-transformers model 'all-distilroberta-v1'...")
            _local_model = SentenceTransformer('all-distilroberta-v1')
            logger.info("Local model loaded successfully.")
        except (ImportError, OSError) as e:
            logger.warning(f"SentenceTransformers/PyTorch loading failed (possibly blocked by Windows group policies): {e}")
            logger.warning("Loading deterministic MockSentenceTransformer helper instead.")
            _local_model = MockSentenceTransformer()
    return _local_model

def get_embedding(text: str) -> List[float]:
    """Generates embedding vector for a given text query/doc."""
    if not text:
        return [0.0] * 768

    load_dotenv(override=True)
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    # 1. Try Gemini Embeddings (Primary)
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            # text-embedding-004 returns 768-dimensional vectors
            result = genai.embed_content(
                model="models/embedding-001",
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            logger.warning(f"Gemini embedding generation failed: {e}. Trying OpenAI...")

    # 2. Try OpenAI Embeddings (Fallback 1)
    if openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            # text-embedding-3-small can output custom dimensions (we use 768)
            response = client.embeddings.create(
                input=[text],
                model="text-embedding-3-small",
                dimensions=768
            )
            return response.data[0].embedding
        except Exception as e:
            logger.warning(f"OpenAI embedding generation failed: {e}. Trying local fallback...")

    # 3. Local SentenceTransformers (Fallback 2)
    try:
        model = get_local_model()
        vector = model.encode(text)
        if hasattr(vector, "tolist"):
            return vector.tolist()
        return vector
    except Exception as e:
        logger.error(f"All embedding pathways failed: {e}")
        # Return a dummy vector so the system doesn't crash during dry-runs
        return [0.0] * 768

def get_embeddings(texts: List[str]) -> List[List[float]]:
    """Generates embedding vectors for a list of texts."""
    if not texts:
        return []

    load_dotenv(override=True)
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    # 1. Try Gemini Embeddings (Primary)
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            result = genai.embed_content(
                model="models/embedding-001",
                content=texts,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            logger.warning(f"Gemini bulk embeddings failed: {e}. Trying OpenAI...")

    # 2. Try OpenAI Embeddings (Fallback 1)
    if openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            response = client.embeddings.create(
                input=texts,
                model="text-embedding-3-small",
                dimensions=768
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            logger.warning(f"OpenAI bulk embeddings failed: {e}. Trying local fallback...")

    # 3. Local SentenceTransformers (Fallback 2)
    try:
        model = get_local_model()
        vectors = model.encode(texts)
        if hasattr(vectors, "tolist"):
            return vectors.tolist()
        return vectors
    except Exception as e:
        logger.error(f"All bulk embedding pathways failed: {e}")
        return [[0.0] * 768 for _ in range(len(texts))]
