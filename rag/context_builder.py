from __future__ import annotations

from typing import Any, Dict, List


def build_context(
    results: List[Dict[str, Any]],
    max_characters: int = 12000,
) -> str:
    """Build a bounded context string from retrieved chunks."""
    if max_characters < 1:
        raise ValueError("max_characters must be positive.")

    sections: List[str] = []
    total = 0

    for result in results:
        text = str(result.get("text", "")).strip()
        if not text:
            continue

        label = format_source_label(result)
        block = f"[{label}]\n{text}"

        remaining = max_characters - total
        if remaining <= 0:
            break

        if len(block) > remaining:
            block = block[:remaining].rstrip()

        sections.append(block)
        total += len(block)

    return "\n\n".join(sections)


def format_source_label(result: Dict[str, Any]) -> str:
    """Create a human-readable source label from chunk metadata."""
    document = result.get("document_name") or "Unknown document"
    page = result.get("page_number")
    section = result.get("section")
    machine_id = result.get("machine_id")

    parts = [str(document)]

    if page is not None:
        parts.append(f"page {page}")

    if section:
        parts.append(f"section {section}")

    if machine_id:
        parts.append(f"machine {machine_id}")

    return " | ".join(parts)


def build_sources(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return citation-ready source metadata."""
    sources: List[Dict[str, Any]] = []

    for rank, result in enumerate(results, start=1):
        sources.append(
            {
                "rank": rank,
                "chunk_id": result.get("chunk_id"),
                "document_name": result.get("document_name"),
                "page_number": result.get("page_number"),
                "section": result.get("section"),
                "document_type": result.get("document_type"),
                "machine_id": result.get("machine_id"),
                "similarity": result.get("similarity"),
            }
        )

    return sources
