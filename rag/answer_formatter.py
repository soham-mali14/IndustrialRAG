from __future__ import annotations
import re
from typing import Iterable
from .citations import SourceCitation, format_citations

_CITATION_PATTERN=re.compile(r'\[(S\d+)\]')
def append_source_section(answer: str, citations: list[SourceCitation]) -> str:
    clean=(answer or '').strip()
    if not citations: return clean
    sources=format_citations(citations)
    return f'{clean}\n\nSources:\n{sources}' if clean else f'Sources:\n{sources}'
def validate_citation_ids(answer: str, citations: Iterable[SourceCitation]) -> list[str]:
    valid={c.citation_id for c in citations}
    return sorted(set(_CITATION_PATTERN.findall(answer or ''))-valid)
