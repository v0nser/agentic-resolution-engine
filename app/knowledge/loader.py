"""Markdown Knowledge Base Loader and Chunking Engine."""

from dataclasses import dataclass
from pathlib import Path
import re
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class KnowledgeChunk:
    """A semantic section or chunk of a knowledge base markdown document."""

    chunk_id: str
    document: str
    heading: str
    text: str
    embedding: list[float] | None = None


def load_knowledge_chunks(kb_dir: str = "knowledge_base") -> list[KnowledgeChunk]:
    """
    Scan markdown files in knowledge_base directory and split by headings.
    """
    kb_path = Path(kb_dir)
    chunks: list[KnowledgeChunk] = []

    if not kb_path.exists():
        logger.warning(f"Knowledge base directory '{kb_dir}' does not exist.")
        return chunks

    for file_path in sorted(kb_path.glob("*.md")):
        doc_name = file_path.name
        content = file_path.read_text(encoding="utf-8")

        # Split markdown content by headings (# or ## or ###)
        sections = re.split(r"\n(?=#{1,3}\s+)", content)

        for idx, sec in enumerate(sections):
            trimmed = sec.strip()
            if not trimmed:
                continue

            lines = trimmed.split("\n")
            first_line = lines[0].strip()

            if first_line.startswith("#"):
                heading = re.sub(r"^#{1,3}\s+", "", first_line).strip()
                body = "\n".join(lines[1:]).strip()
            else:
                heading = "General"
                body = trimmed

            chunk_text = f"{heading}\n{body}" if body else heading

            chunks.append(
                KnowledgeChunk(
                    chunk_id=f"{doc_name}:{idx}",
                    document=doc_name,
                    heading=heading,
                    text=chunk_text,
                )
            )

    logger.info(f"Loaded {len(chunks)} chunks across markdown documents in '{kb_dir}'")
    return chunks
