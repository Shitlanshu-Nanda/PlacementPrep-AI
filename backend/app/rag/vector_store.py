"""ChromaDB dual-collection vector store interface."""

import os
from typing import Any, Dict, List, Optional
import chromadb
from chromadb.api import ClientAPI
from chromadb.api.models.Collection import Collection

from app.core.config import settings
from app.rag.embeddings import get_embedding_function
from app.utils.logger import logger

_chroma_client: Optional[ClientAPI] = None


def get_chroma_client() -> ClientAPI:
    """Return or initialize singleton ChromaDB persistent client."""
    global _chroma_client
    if _chroma_client is None:
        os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        logger.info(f"Initialized ChromaDB PersistentClient at '{settings.CHROMA_PERSIST_DIR}'")
    return _chroma_client


def get_personal_collection() -> Collection:
    """Retrieve or create the student personal documents vector collection."""
    client = get_chroma_client()
    emb_fn = get_embedding_function()
    return client.get_or_create_collection(
        name="personal_documents",
        embedding_function=emb_fn,
        metadata={"description": "Student private uploaded documents with mandatory user isolation"},
    )


def get_common_collection() -> Collection:
    """Retrieve or create the common placement knowledge vector collection."""
    client = get_chroma_client()
    emb_fn = get_embedding_function()
    return client.get_or_create_collection(
        name="common_documents",
        embedding_function=emb_fn,
        metadata={"description": "Verified common placement study notes and reference materials"},
    )


def add_chunks_to_collection(
    collection_name: str,
    ids: List[str],
    documents: List[str],
    metadatas: List[Dict[str, Any]],
) -> None:
    """Add text chunks with full metadata to designated vector collection."""
    if not ids or not documents:
        return

    col = get_personal_collection() if collection_name == "personal_documents" else get_common_collection()
    col.add(ids=ids, documents=documents, metadatas=metadatas)
    logger.info(f"Added {len(ids)} chunks to '{collection_name}' collection.")


def query_personal_collection(
    query: str,
    user_id: str,
    top_k: int = 4,
) -> Dict[str, Any]:
    """
    Query personal documents with strict, mandatory user_id metadata filtering.
    Guarantees cross-tenant data isolation.
    """
    col = get_personal_collection()
    count = col.count()
    if count == 0:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

    results = col.query(
        query_texts=[query],
        n_results=min(top_k, count),
        where={"user_id": user_id},
    )
    return results


def query_common_collection(
    query: str,
    top_k: int = 4,
) -> Dict[str, Any]:
    """Query verified common placement knowledge collection."""
    col = get_common_collection()
    count = col.count()
    if count == 0:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

    results = col.query(
        query_texts=[query],
        n_results=min(top_k, count),
    )
    return results


def delete_personal_doc_vectors(user_id: str, doc_id: str) -> None:
    """
    Delete all vector embeddings for a given document under strict user_id scoping.
    Prevents any unauthorized or cross-user deletion.
    """
    col = get_personal_collection()
    try:
        col.delete(
            where={
                "$and": [
                    {"user_id": {"$eq": user_id}},
                    {"doc_id": {"$eq": doc_id}},
                ]
            }
        )
        logger.info(f"Deleted vector chunks for doc_id='{doc_id}' and user_id='{user_id}'")
    except Exception as e:
        logger.warning(f"Error executing scoped vector deletion: {e}")
        # Fallback query-then-delete
        try:
            records = col.get(where={"user_id": user_id})
            ids_to_del = [
                rec_id
                for rec_id, meta in zip(records["ids"], records["metadatas"])
                if meta and meta.get("doc_id") == doc_id
            ]
            if ids_to_del:
                col.delete(ids=ids_to_del)
                logger.info(f"Fallback deleted {len(ids_to_del)} chunks for doc_id='{doc_id}'")
        except Exception as fallback_e:
            logger.error(f"Fallback deletion failed: {fallback_e}")
