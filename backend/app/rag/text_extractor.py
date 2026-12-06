"""Document text extraction and semantic chunking with rich metadata."""

import os
from typing import Any, Dict, List
import docx
import pypdf
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.core.exceptions import FileProcessingException
from app.utils.logger import logger


class DocumentChunk:
    """Represents a discrete text chunk with placement metadata."""

    def __init__(
        self,
        chunk_id: str,
        text: str,
        metadata: Dict[str, Any],
    ):
        self.chunk_id = chunk_id
        self.text = text
        self.metadata = metadata


def extract_and_chunk_file(
    file_path: str,
    filename: str,
    doc_id: str,
    user_id: str,
    source_type: str = "personal",
) -> List[DocumentChunk]:
    """
    Extract text content from PDF, DOCX, or TXT file and split into chunks
    with mandatory metadata: filename, page/section, user_id, source_type, doc_id.
    """
    ext = os.path.splitext(filename)[1].lower()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.RAG_CHUNK_SIZE,
        chunk_overlap=settings.RAG_CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: List[DocumentChunk] = []

    try:
        if ext == ".pdf":
            reader = pypdf.PdfReader(file_path)
            for page_idx, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                if not page_text.strip():
                    continue
                page_chunks = splitter.split_text(page_text)
                for chunk_idx, text_chunk in enumerate(page_chunks):
                    cid = f"{doc_id}_p{page_idx + 1}_c{chunk_idx}"
                    metadata = {
                        "filename": filename,
                        "page": f"Page {page_idx + 1}",
                        "user_id": user_id,
                        "source_type": source_type,
                        "doc_id": doc_id,
                        "chunk_index": len(chunks),
                    }
                    chunks.append(DocumentChunk(chunk_id=cid, text=text_chunk, metadata=metadata))

        elif ext == ".docx":
            doc = docx.Document(file_path)
            current_heading = "Overview"
            current_paragraphs: List[str] = []
            section_idx = 1

            for p in doc.paragraphs:
                text = p.text.strip()
                if not text:
                    continue
                if p.style.name.startswith("Heading"):
                    if current_paragraphs:
                        full_section_text = "\n".join(current_paragraphs)
                        sec_chunks = splitter.split_text(full_section_text)
                        for c_idx, tc in enumerate(sec_chunks):
                            cid = f"{doc_id}_s{section_idx}_c{c_idx}"
                            metadata = {
                                "filename": filename,
                                "page": f"Section: {current_heading}",
                                "user_id": user_id,
                                "source_type": source_type,
                                "doc_id": doc_id,
                                "chunk_index": len(chunks),
                            }
                            chunks.append(DocumentChunk(chunk_id=cid, text=tc, metadata=metadata))
                        current_paragraphs = []
                        section_idx += 1
                    current_heading = text
                else:
                    current_paragraphs.append(text)

            if current_paragraphs:
                full_section_text = "\n".join(current_paragraphs)
                sec_chunks = splitter.split_text(full_section_text)
                for c_idx, tc in enumerate(sec_chunks):
                    cid = f"{doc_id}_s{section_idx}_c{c_idx}"
                    metadata = {
                        "filename": filename,
                        "page": f"Section: {current_heading}",
                        "user_id": user_id,
                        "source_type": source_type,
                        "doc_id": doc_id,
                        "chunk_index": len(chunks),
                    }
                    chunks.append(DocumentChunk(chunk_id=cid, text=tc, metadata=metadata))

        elif ext == ".txt":
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
            except UnicodeDecodeError:
                with open(file_path, "r", encoding="latin-1", errors="ignore") as f:
                    content = f.read()

            # Split into major sections if separated by markdown headers or triple dashes
            raw_sections = content.split("\n## ")
            if len(raw_sections) > 1:
                for s_idx, sec_content in enumerate(raw_sections):
                    lines = sec_content.strip().split("\n")
                    header = lines[0].replace("#", "").strip() if lines else f"Part {s_idx + 1}"
                    sec_text = "\n".join(lines[1:]) if len(lines) > 1 else sec_content
                    sec_chunks = splitter.split_text(sec_text)
                    for c_idx, tc in enumerate(sec_chunks):
                        cid = f"{doc_id}_sec{s_idx + 1}_c{c_idx}"
                        metadata = {
                            "filename": filename,
                            "page": f"Section: {header[:40]}",
                            "user_id": user_id,
                            "source_type": source_type,
                            "doc_id": doc_id,
                            "chunk_index": len(chunks),
                        }
                        chunks.append(DocumentChunk(chunk_id=cid, text=tc, metadata=metadata))
            else:
                raw_chunks = splitter.split_text(content)
                for c_idx, tc in enumerate(raw_chunks):
                    cid = f"{doc_id}_c{c_idx}"
                    metadata = {
                        "filename": filename,
                        "page": f"Section {c_idx + 1}",
                        "user_id": user_id,
                        "source_type": source_type,
                        "doc_id": doc_id,
                        "chunk_index": len(chunks),
                    }
                    chunks.append(DocumentChunk(chunk_id=cid, text=tc, metadata=metadata))
        else:
            raise FileProcessingException(f"Unsupported format '{ext}'.")

    except Exception as e:
        logger.error(f"Error parsing file '{filename}': {e}")
        if isinstance(e, FileProcessingException):
            raise e
        raise FileProcessingException(f"Failed to extract text from '{filename}': {str(e)}")

    logger.info(f"Extracted {len(chunks)} chunks from '{filename}'")
    return chunks
