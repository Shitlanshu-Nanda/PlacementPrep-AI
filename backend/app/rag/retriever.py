"""Dual-knowledge multi-source retriever with grounded citation extraction."""

from typing import Any, Dict, List, Literal, Tuple
from app.rag.vector_store import query_common_collection, query_personal_collection
from app.schemas.rag import Citation
from app.utils.logger import logger


class RetrievedItem:
    """Represents a retrieved document chunk with contextual labeling."""

    def __init__(
        self,
        doc_id: str,
        text: str,
        metadata: Dict[str, Any],
        distance: float,
        origin_label: str,
    ):
        self.doc_id = doc_id
        self.text = text
        self.metadata = metadata
        self.distance = distance
        self.origin_label = origin_label


class DualKnowledgeRetriever:
    """Orchestrates retrieval across student personal notes and curated placement knowledge."""

    def retrieve(
        self,
        query: str,
        user_id: str,
        source_mode: Literal["my_docs", "placement_lib", "both"] = "both",
        top_k: int = 4,
    ) -> Tuple[List[RetrievedItem], List[Citation], str]:
        """
        Execute dual-knowledge retrieval based on requested source_mode.
        Returns:
            - items: list of RetrievedItem objects
            - citations: grounded Citation objects
            - context_text: merged, formatted context block
        """
        items: List[RetrievedItem] = []

        # 1. Retrieve from personal documents (Enforcing user_id boundary)
        if source_mode in ("my_docs", "both"):
            p_res = query_personal_collection(query=query, user_id=user_id, top_k=top_k)
            if p_res and p_res.get("ids") and p_res["ids"][0]:
                ids = p_res["ids"][0]
                docs = p_res["documents"][0]
                metas = p_res["metadatas"][0]
                dists = p_res.get("distances", [[0.0] * len(ids)])[0]

                for cid, doc, meta, dist in zip(ids, docs, metas, dists):
                    fname = meta.get("filename", "Personal Document")
                    items.append(
                        RetrievedItem(
                            doc_id=cid,
                            text=doc,
                            metadata=meta,
                            distance=dist if dist is not None else 0.0,
                            origin_label=f"[Personal: {fname}]",
                        )
                    )

        # 2. Retrieve from common placement knowledge library
        if source_mode in ("placement_lib", "both"):
            c_res = query_common_collection(query=query, top_k=top_k)
            if c_res and c_res.get("ids") and c_res["ids"][0]:
                ids = c_res["ids"][0]
                docs = c_res["documents"][0]
                metas = c_res["metadatas"][0]
                dists = c_res.get("distances", [[0.0] * len(ids)])[0]

                for cid, doc, meta, dist in zip(ids, docs, metas, dists):
                    fname = meta.get("filename", "Placement Resource")
                    items.append(
                        RetrievedItem(
                            doc_id=cid,
                            text=doc,
                            metadata=meta,
                            distance=dist if dist is not None else 0.0,
                            origin_label=f"[Placement Resource: {fname}]",
                        )
                    )

        # Build grounded citations (deduplicated by filename + page)
        citations: List[Citation] = []
        seen_keys = set()
        context_blocks: List[str] = []

        for item in items:
            fname = item.metadata.get("filename", "Unknown Document")
            page_or_sec = item.metadata.get("page", "General")
            source_type = item.metadata.get("source_type", "personal" if "Personal" in item.origin_label else "common")
            key = (fname, page_or_sec)

            # Generate concise, non-empty grounded snippet from the actual chunk
            snippet = item.text.strip().replace("\n", " ")
            if len(snippet) > 200:
                snippet = snippet[:197] + "..."

            if key not in seen_keys:
                seen_keys.add(key)
                citations.append(
                    Citation(
                        filename=fname,
                        page_or_section=page_or_sec,
                        snippet=snippet,
                        source_type=source_type,
                    )
                )

            # Format chunk for context window
            block = (
                f"Source: {item.origin_label} | {page_or_sec}\n"
                f"Content: {item.text.strip()}\n"
            )
            context_blocks.append(block)

        combined_context = "\n---\n".join(context_blocks)
        logger.info(
            f"DualKnowledgeRetriever: query='{query[:30]}...', mode='{source_mode}', "
            f"retrieved={len(items)} chunks, citations={len(citations)}"
        )
        return items, citations, combined_context
