"""RAG response generation with strict grounding and citation attribution."""

from typing import List, Literal, Optional
from app.core.config import settings
from app.rag.retriever import RetrievedItem
from app.schemas.rag import Citation
from app.utils.logger import logger


def generate_rag_answer(
    query: str,
    retrieved_items: List[RetrievedItem],
    citations: List[Citation],
    context_text: str,
    source_mode: Literal["my_docs", "placement_lib", "both"] = "both",
) -> str:
    """
    Generate a grounded conversational answer using LLM when configured,
    or a structured analytical synthesis from the retrieved context.
    """
    if not retrieved_items:
        mode_desc = {
            "my_docs": "your uploaded personal documents",
            "placement_lib": "the common placement library",
            "both": "both your documents and the placement knowledge base",
        }.get(source_mode, "the knowledge base")
        return (
            f"No relevant study materials found in {mode_desc} matching your query: '{query}'. "
            "Please try rephrasing your question or uploading relevant study notes."
        )

    # 1. Attempt generation via Google Gemini if API key is provided
    if settings.APP_ENV != "testing" and settings.LLM_PROVIDER == "gemini" and settings.GOOGLE_API_KEY and not settings.GOOGLE_API_KEY.startswith("your_"):
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GOOGLE_API_KEY,
                temperature=0.2,
            )
            system_prompt = (
                "You are PlacementPrep AI, an expert technical interview and placement mentor. "
                "Answer the student's question accurately using ONLY the provided verified context. "
                "Explicitly attribute concepts to their sources (e.g., [Personal: doc.pdf] or [Placement Resource: DSA_Notes.txt]). "
                "Do not invent facts or cite non-existent sources."
            )
            human_prompt = (
                f"Question: {query}\n\n"
                f"Verified Context:\n{context_text}\n\n"
                "Provide a clear, structured, and interview-ready answer:"
            )
            resp = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=human_prompt)])
            return resp.content
        except Exception as e:
            logger.warning(f"Gemini LLM call failed: {e}. Falling back to deterministic synthesis.")

    # 2. Attempt generation via OpenAI if API key is provided
    elif settings.APP_ENV != "testing" and settings.LLM_PROVIDER == "openai" and settings.OPENAI_API_KEY and not settings.OPENAI_API_KEY.startswith("your_"):
        try:
            from langchain_openai import ChatOpenAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatOpenAI(
                model=settings.OPENAI_MODEL,
                api_key=settings.OPENAI_API_KEY,
                temperature=0.2,
            )
            system_prompt = (
                "You are PlacementPrep AI, an expert technical interview and placement mentor. "
                "Answer the student's question accurately using ONLY the provided verified context. "
                "Do not hallucinate or cite non-existent sources."
            )
            human_prompt = (
                f"Question: {query}\n\n"
                f"Verified Context:\n{context_text}\n\n"
                "Provide a clear, structured, and interview-ready answer:"
            )
            resp = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=human_prompt)])
            return resp.content
        except Exception as e:
            logger.warning(f"OpenAI LLM call failed: {e}. Falling back to deterministic synthesis.")

    # 3. Deterministic Grounded Synthesis (Offline / Testing / API fallback)
    lines: List[str] = [
        f"### Placement Preparation Summary: {query}\n",
        "Based on verified knowledge retrieved for your query:\n",
    ]

    for idx, item in enumerate(retrieved_items[:4]):
        origin = item.origin_label
        sec = item.metadata.get("page", "Topic")
        lines.append(f"#### {idx + 1}. From {origin} ({sec})")
        # Extract key informative lines from the chunk
        content_lines = [
            l.strip()
            for l in item.text.split("\n")
            if l.strip() and not l.strip().startswith("#")
        ]
        summary_text = "\n".join(content_lines[:6]) if content_lines else item.text.strip()[:300]
        lines.append(f"{summary_text}\n")

    lines.append("---")
    lines.append("**Grounded References:**")
    for cit in citations:
        lines.append(f"- **{cit.filename}** ({cit.page_or_section}) [{cit.source_type.upper()}]")

    return "\n".join(lines)
