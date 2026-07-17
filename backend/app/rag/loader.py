"""
Loads all Markdown files from the knowledge-base directory and splits them
into chunks by heading (## sections), so each chunk stays semantically
coherent and traceable back to its source file + heading for citations.
"""
import os
import re
from dataclasses import dataclass


@dataclass
class KBChunk:
    id: str
    source_file: str
    heading: str
    content: str


def _split_by_heading(text: str) -> list[tuple[str, str]]:
    """
    Splits markdown text into (heading, body) pairs using '##' as the
    section boundary. Content before the first '##' is attached to the
    document's '#' title if present, else labeled 'Overview'.
    """
    lines = text.splitlines()
    sections: list[tuple[str, list[str]]] = []
    current_heading = "Overview"
    current_body: list[str] = []

    title_match = re.match(r"^#\s+(.*)", lines[0]) if lines else None
    if title_match:
        current_heading = title_match.group(1).strip()
        lines = lines[1:]

    for line in lines:
        heading_match = re.match(r"^##\s+(.*)", line)
        if heading_match:
            if current_body:
                sections.append((current_heading, current_body))
            current_heading = heading_match.group(1).strip()
            current_body = []
        else:
            current_body.append(line)

    if current_body:
        sections.append((current_heading, current_body))

    return [(h, "\n".join(b).strip()) for h, b in sections if "\n".join(b).strip()]


def load_knowledge_base(kb_dir: str) -> list[KBChunk]:
    """Reads every .md file in kb_dir and returns heading-level chunks."""
    chunks: list[KBChunk] = []

    if not os.path.isdir(kb_dir):
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    for filename in sorted(os.listdir(kb_dir)):
        if not filename.endswith(".md"):
            continue
        filepath = os.path.join(kb_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()

        sections = _split_by_heading(text)
        for idx, (heading, body) in enumerate(sections):
            chunk_id = f"{filename}::{idx}::{heading}"[:200]
            chunks.append(
                KBChunk(
                    id=chunk_id,
                    source_file=filename,
                    heading=heading,
                    content=body,
                )
            )

    return chunks
