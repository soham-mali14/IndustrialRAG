"""Prompt construction for the IndustrialRAG LLM layer."""

from __future__ import annotations

from typing import Iterable, Optional


SYSTEM_INSTRUCTIONS = """You are an Industrial Intelligence Copilot.
Answer using the supplied industrial context.
Do not invent facts that are not supported by the context.
If the context does not contain enough information, clearly say that the
available documents do not provide enough information.
Prefer concise, practical answers.
When source labels are supplied, mention the relevant source labels in the answer.
"""


def build_prompt(
    query: str,
    context: str,
    sources: Optional[Iterable[str]] = None,
) -> str:
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    source_text = ""
    if sources:
        source_text = "\n".join(f"- {source}" for source in sources)

    return f"""{SYSTEM_INSTRUCTIONS}

User question:
{query.strip()}

Retrieved industrial context:
{context.strip() if context and context.strip() else "(No relevant context was retrieved.)"}

Available source labels:
{source_text if source_text else "(No source labels available.)"}

Final answer:
"""
