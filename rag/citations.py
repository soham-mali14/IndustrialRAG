from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any, Mapping, Optional

@dataclass(frozen=True)
class SourceCitation:
    citation_id: str
    document_name: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    machine_id: Optional[str] = None
    similarity_score: Optional[float] = None
    def to_dict(self) -> dict[str, Any]: return asdict(self)
    def label(self) -> str:
        parts=[self.document_name or 'Unknown document']
        if self.page_number is not None: parts.append(f'page {self.page_number}')
        if self.section: parts.append(f'section {self.section}')
        if self.machine_id: parts.append(f'machine {self.machine_id}')
        return ' | '.join(parts)

def citation_from_result(result: Mapping[str, Any], citation_id: str) -> SourceCitation:
    metadata=result.get('metadata', {})
    if not isinstance(metadata, Mapping): metadata={}
    name=metadata.get('document_name') or metadata.get('source') or result.get('document_name') or 'Unknown document'
    page=metadata.get('page_number', metadata.get('page'))
    try: page=int(page) if page is not None and str(page).strip() else None
    except (TypeError,ValueError): page=None
    score=result.get('score', metadata.get('similarity_score'))
    try: score=float(score) if score is not None else None
    except (TypeError,ValueError): score=None
    return SourceCitation(citation_id,str(name),page,metadata.get('section'),metadata.get('machine_id'),score)

def build_citations(results: list[Mapping[str, Any]]) -> list[SourceCitation]:
    out=[]; seen=set()
    for result in results:
        c=citation_from_result(result,f'S{len(out)+1}')
        key=(c.document_name,c.page_number,c.section,c.machine_id)
        if key in seen: continue
        seen.add(key)
        out.append(SourceCitation(f'S{len(out)+1}',c.document_name,c.page_number,c.section,c.machine_id,c.similarity_score))
    return out

def format_citations(citations: list[SourceCitation]) -> str:
    return 'No sources available.' if not citations else '\n'.join(f'[{c.citation_id}] {c.label()}' for c in citations)
