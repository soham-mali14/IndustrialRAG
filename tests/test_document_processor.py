from pathlib import Path

import pytest

from rag.document_processor import DocumentProcessingError, process_document


def test_txt_extraction_and_chunk_metadata(tmp_path: Path) -> None:
    path = tmp_path / "motor_manual.txt"
    path.write_text(
        "MOTOR MAINTENANCE\n\n"
        + ("Inspect bearing condition and lubrication before restart. " * 20),
        encoding="utf-8",
    )

    result = process_document(path, chunk_size=200, chunk_overlap=30, machine_id="CNC-001")

    assert result.document_name == "motor_manual.txt"
    assert result.document_type == "txt"
    assert len(result.pages) == 1
    assert result.chunks
    assert result.chunks[0].page_number == 1
    assert result.chunks[0].document_name == "motor_manual.txt"
    assert result.chunks[0].machine_id == "CNC-001"
    assert result.chunks[0].chunk_id.startswith("motor_manual-")


def test_csv_extraction(tmp_path: Path) -> None:
    path = tmp_path / "machines.csv"
    path.write_text(
        "machine_id,status\nCNC-001,WARNING\nPUMP-003,ONLINE\n",
        encoding="utf-8",
    )

    result = process_document(path)

    assert result.document_type == "csv"
    assert result.pages[0].section == "CSV Data"
    assert "CNC-001" in result.chunks[0].text


def test_unsupported_file_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "notes.exe"
    path.write_text("not supported", encoding="utf-8")

    with pytest.raises(DocumentProcessingError, match="Unsupported document type"):
        process_document(path)


def test_invalid_chunk_settings(tmp_path: Path) -> None:
    path = tmp_path / "manual.txt"
    path.write_text("Industrial maintenance information", encoding="utf-8")

    with pytest.raises(ValueError):
        process_document(path, chunk_size=100, chunk_overlap=100)
