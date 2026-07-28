"""
RAG Store — ChromaDB operations.

Handles:
  - Storing chunked text (resume + JD) with session metadata
  - Retrieving top-K similar chunks for a given query + session
"""

import logging
from typing import List

import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

from config import settings

logger = logging.getLogger(__name__)

# ── ChromaDB client (persistent local storage) ────────────────────────────────
_chroma_client = None
_collection = None


def _get_client():
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path=settings.chromadb_persist_dir)
    return _chroma_client


def _get_collection():
    global _collection
    if _collection is None:
        embed_fn = OllamaEmbeddingFunction(
            model_name=settings.ollama_embed_model,
            url=f"{settings.ollama_base_url}/api/embeddings",
        )
        _collection = _get_client().get_or_create_collection(
            name="interview_kb",
            embedding_function=embed_fn,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("[RAG Store] ChromaDB collection 'interview_kb' ready.")
    return _collection


# ── Store ─────────────────────────────────────────────────────────────────────
def store_chunks(chunks: List[str], session_id: str, source: str) -> None:
    """
    Embed and store text chunks in ChromaDB.

    Args:
        chunks:     List of text chunks to store.
        session_id: UUID string of the current session (used as metadata filter).
        source:     "resume" or "jd" — stored as metadata for clarity.
    """
    collection = _get_collection()

    documents = chunks
    metadatas = [{"session_id": session_id, "source": source} for _ in chunks]
    ids = [f"{session_id}_{source}_{i}" for i in range(len(chunks))]

    collection.upsert(documents=documents, metadatas=metadatas, ids=ids)
    logger.info(
        "[RAG Store] Stored %d chunks | session=%s | source=%s",
        len(chunks),
        session_id,
        source,
    )


# ── Retrieve ──────────────────────────────────────────────────────────────────
def retrieve_context(query: str, session_id: str, top_k: int = None) -> str:
    """
    Retrieve the most relevant chunks from ChromaDB for a given query.

    Args:
        query:      The search query (e.g., a skill or topic name).
        session_id: Filter results to this session only.
        top_k:      Number of results to return. Defaults to settings.rag_top_k.

    Returns:
        A single concatenated string of the top-K chunks.
    """
    if top_k is None:
        top_k = settings.rag_top_k

    collection = _get_collection()

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where={"session_id": session_id},
    )

    docs = results.get("documents", [[]])[0]
    context = "\n\n---\n\n".join(docs) if docs else ""

    logger.info(
        "[RAG Store] Retrieved %d chunks for query='%s' | session=%s",
        len(docs),
        query[:50],
        session_id,
    )
    return context


# ── Cleanup ───────────────────────────────────────────────────────────────────
def delete_session_chunks(session_id: str) -> None:
    """Remove all chunks belonging to a specific session."""
    collection = _get_collection()
    collection.delete(where={"session_id": session_id})
    logger.info("[RAG Store] Deleted all chunks for session=%s", session_id)
