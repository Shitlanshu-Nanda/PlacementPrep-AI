"""Dual-Knowledge RAG Subsystem package."""

from app.rag.embeddings import FastDeterministicEmbedding, get_embedding_function
from app.rag.vector_store import (
    get_chroma_client,
    get_personal_collection,
    get_common_collection,
    add_chunks_to_collection,
    query_personal_collection,
    query_common_collection,
    delete_personal_doc_vectors,
)
from app.rag.text_extractor import extract_and_chunk_file, DocumentChunk
from app.rag.seed_data import seed_placement_knowledge
from app.rag.retriever import DualKnowledgeRetriever, RetrievedItem
from app.rag.generator import generate_rag_answer

__all__ = [
    "FastDeterministicEmbedding",
    "get_embedding_function",
    "get_chroma_client",
    "get_personal_collection",
    "get_common_collection",
    "add_chunks_to_collection",
    "query_personal_collection",
    "query_common_collection",
    "delete_personal_doc_vectors",
    "extract_and_chunk_file",
    "DocumentChunk",
    "seed_placement_knowledge",
    "DualKnowledgeRetriever",
    "RetrievedItem",
    "generate_rag_answer",
]
