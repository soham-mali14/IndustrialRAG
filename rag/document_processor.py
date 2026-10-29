"""Industrial document loading, validation, section detection, and chunking."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}
DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 150


@dataclass(frozen=True)
class DocumentChunk:
    """A chunk of source text with traceable document metadata."""

    document_name: str
    page_number: int
    section: str | None
    chunk_id: str
    document_type: str
    text: str
    machine_id: str | None = None


@dataclass(frozen=True)
class ExtractedPage:
    """Text extracted from one logical source page."""

    page_number: int
    text: str
    section: str | None = None


@dataclass(frozen=True)
class ProcessedDocument:
    """Complete result of document extraction and chunking."""

    document_name: str
    document_type: str
    pages: list[ExtractedPage]
    chunks: list[DocumentChunk]


class DocumentProcessingError(Exception):
    """Raised when a document cannot be safely processed."""


def validate_file(path: str | Path) -> Path:
    """Validate that a source file exists and has a supported extension."""
    file_path = Path(path)
    if not file_path.exists():
        raise DocumentProcessingError(f"Document does not exist: {file_path}")
    if not file_path.is_file():
        raise DocumentProcessingError(f"Document path is not a file: {file_path}")
    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise DocumentProcessingError(
            f"Unsupported document type '{file_path.suffix}'. Supported: {supported}"
        )
    if file_path.stat().st_size == 0:
        raise DocumentProcessingError(f"Document is empty: {file_path}")
    return file_path


def extract_document(path: str | Path) -> tuple[str, list[ExtractedPage]]:
    """Extract text while preserving logical page/record boundaries."""
    file_path = validate_file(path)
    extension = file_path.suffix.lower()

    try:
        if extension == ".pdf":
            pages = _extract_pdf(file_path)
        elif extension == ".docx":
            pages = _extract_docx(file_path)
        elif extension == ".txt":
            pages = _extract_txt(file_path)
        elif extension == ".csv":
            pages = _extract_csv(file_path)
        else:  # Defensive; validate_file already checks this.
            raise DocumentProcessingError(f"Unsupported extension: {extension}")
    except DocumentProcessingError:
        raise
    except Exception as exc:
        raise DocumentProcessingError(
            f"Failed to extract '{file_path.name}': {exc}"
        ) from exc

    if not any(page.text.strip() for page in pages):
        raise DocumentProcessingError(
            f"No readable text was extracted from '{file_path.name}'."
        )

    return extension.lstrip("."), pages


def process_document(
    path: str | Path,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    machine_id: str | None = None,
) -> ProcessedDocument:
    """Extract and chunk a supported industrial document."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and smaller than chunk_size")

    file_path = validate_file(path)
    document_type, pages = extract_document(file_path)
    chunks = chunk_pages(
        pages,
        document_name=file_path.name,
        document_type=document_type,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        machine_id=machine_id,
    )
    return ProcessedDocument(
        document_name=file_path.name,
        document_type=document_type,
        pages=pages,
        chunks=chunks,
    )


def chunk_pages(
    pages: Iterable[ExtractedPage],
    *,
    document_name: str,
    document_type: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    machine_id: str | None = None,
) -> list[DocumentChunk]:
    """Chunk each page independently so page citations remain accurate."""
    chunks: list[DocumentChunk] = []
    counter = 1

    for page in pages:
        text = _normalise_text(page.text)
        if not text:
            continue

        pieces = _split_text(text, chunk_size, chunk_overlap)
        for piece in pieces:
            chunks.append(
                DocumentChunk(
                    document_name=document_name,
                    page_number=page.page_number,
                    section=page.section,
                    chunk_id=f"{Path(document_name).stem}-{counter:05d}",
                    document_type=document_type,
                    text=piece,
                    machine_id=machine_id,
                )
            )
            counter += 1

    return chunks


def detect_section(text: str) -> str | None:
    """Detect common industrial-document heading patterns heuristically."""
    first_line = next((line.strip() for line in text.splitlines() if line.strip()), "")
    if not first_line:
        return None

    if first_line.startswith("#"):
        return first_line.lstrip("#").strip()

    if re.match(r"^(\d+(?:\.\d+)*|[A-Z])(?:[.)]|\s{1,})\s+.+$", first_line):
        return first_line

    words = first_line.split()
    if len(words) <= 10 and not first_line.endswith((".", ":", ";", ",")):
        if first_line.isupper() or first_line.istitle():
            return first_line

    return None


def _extract_pdf(path: Path) -> list[ExtractedPage]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    if reader.is_encrypted:
        try:
            if reader.decrypt("") == 0:
                raise DocumentProcessingError(
                    f"Encrypted PDF requires a password: {path.name}"
                )
        except Exception as exc:
            if isinstance(exc, DocumentProcessingError):
                raise
            raise DocumentProcessingError(
                f"Encrypted PDF cannot be opened: {path.name}"
            ) from exc

    pages: list[ExtractedPage] = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(
            ExtractedPage(
                page_number=number,
                text=text,
                section=detect_section(text),
            )
        )
    return pages


def _extract_docx(path: Path) -> list[ExtractedPage]:
    from docx import Document

    document = Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    table_lines: list[str] = []
    for table in document.tables:
        for row in table.rows:
            values = [cell.text.strip() for cell in row.cells]
            table_lines.append(" | ".join(values))

    text = "\n".join(paragraphs + table_lines)
    return [ExtractedPage(page_number=1, text=text, section=detect_section(text))]


def _extract_txt(path: Path) -> list[ExtractedPage]:
    text = _read_text_with_fallback(path)
    return [ExtractedPage(page_number=1, text=text, section=detect_section(text))]


def _extract_csv(path: Path) -> list[ExtractedPage]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))

    if not rows:
        return [ExtractedPage(page_number=1, text="")]

    headers = rows[0]
    lines: list[str] = []
    for index, row in enumerate(rows[1:], start=1):
        pairs = []
        for column, value in zip(headers, row):
            if value.strip():
                pairs.append(f"{column}: {value}")
        if pairs:
            lines.append(f"Record {index}: " + "; ".join(pairs))

    if len(rows) == 1:
        lines.append("Headers: " + "; ".join(headers))

    text = "\n".join(lines)
    return [ExtractedPage(page_number=1, text=text, section="CSV Data")]


def _read_text_with_fallback(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise DocumentProcessingError(f"Could not decode text file: {path.name}")


def _normalise_text(text: str) -> str:
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _split_text(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
    """Split text using paragraph/sentence boundaries where possible."""
    if len(text) <= chunk_size:
        return [text]

    paragraphs = re.split(r"\n{2,}", text)
    pieces: list[str] = []
    current = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        candidate = f"{current}\n\n{paragraph}" if current else paragraph
        if len(candidate) <= chunk_size:
            current = candidate
            continue

        if current:
            pieces.append(current.strip())
            overlap = current[-chunk_overlap:] if chunk_overlap else ""
            current = f"{overlap}\n\n{paragraph}".strip()
        else:
            current = paragraph

        while len(current) > chunk_size:
            cut = _find_cut(current, chunk_size)
            pieces.append(current[:cut].strip())
            start = max(0, cut - chunk_overlap)
            current = current[start:].strip()

    if current:
        pieces.append(current.strip())

    return [piece for piece in pieces if piece]


def _find_cut(text: str, limit: int) -> int:
    candidate = text[:limit]
    for marker in (". ", ".\n", "; ", ", ", " "):
        position = candidate.rfind(marker)
        if position >= int(limit * 0.5):
            return position + len(marker.rstrip())
    return limit
