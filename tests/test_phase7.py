
from typing import cast

from rag.pipeline import RAGPipeline
from rag.answer_formatter import append_source_section, validate_citation_ids
from rag.citations import build_citations, format_citations
from rag.generator import RAGGenerator
from rag.llm import MockLLM


def make_result(doc, page, section=None, machine=None, score=0.9):
    return {
        "text": "Example industrial information.",
        "score": score,
        "metadata": {
            "document_name": doc,
            "page_number": page,
            "section": section,
            "machine_id": machine,
        },
    }


def test_build_structured_citations():
    citations = build_citations([
        make_result("manual.pdf", 4, "Safety", "M-01", 0.91),
        make_result("manual.pdf", 5, "Maintenance", "M-01", 0.88),
    ])

    assert len(citations) == 2
    assert citations[0].citation_id == "S1"
    assert citations[0].page_number == 4
    assert citations[0].machine_id == "M-01"


def test_duplicate_source_metadata_is_deduplicated():
    citations = build_citations([
        make_result("manual.pdf", 4, "Safety"),
        make_result("manual.pdf", 4, "Safety"),
    ])

    assert len(citations) == 1


def test_format_citations():
    citations = build_citations([
        make_result("manual.pdf", 4, "Safety"),
    ])

    formatted = format_citations(citations)

    assert "[S1]" in formatted
    assert "manual.pdf" in formatted
    assert "page 4" in formatted
    assert "section Safety" in formatted


def test_append_source_section():
    citations = build_citations([
        make_result("manual.pdf", 4),
    ])

    answer = append_source_section("Check the motor.", citations)

    assert answer.startswith("Check the motor.")
    assert "Sources:" in answer
    assert "[S1]" in answer


def test_validate_citation_ids():
    citations = build_citations([
        make_result("manual.pdf", 4),
    ])

    assert validate_citation_ids("See [S1].", citations) == []
    assert validate_citation_ids("See [S2].", citations) == ["S2"]


class FakePipeline:
    def run(
        self,
        query,
        top_k=None,
        similarity_threshold=0.0,
        max_context_characters=12000,
    ):
        return type(
            "Result",
            (),
            {
                "query": query,
                "context": "Motor temperature is monitored continuously.",
                "sources": ["manual.pdf | page 3"],
                "retrieved_chunks": [
                    make_result(
                        "motor_manual.pdf",
                        3,
                        "Temperature",
                        "M-01",
                        0.91,
                    )
                ],
            },
        )()


def test_generator_returns_structured_citations():
    pipeline = cast(RAGPipeline, FakePipeline())
    generator = RAGGenerator(
        pipeline,
        MockLLM("Temperature is monitored."),
    )

    result = generator.generate("What is monitored?")

    assert result.answer.startswith("Temperature is monitored.")
    assert "Sources:" in result.cited_answer
    assert result.citations[0].citation_id == "S1"
    assert result.sources[0].startswith("motor_manual.pdf")


def test_generator_preserves_model_text_and_adds_sources():
    pipeline = cast(RAGPipeline, FakePipeline())
    generator = RAGGenerator(
        pipeline,
        MockLLM("The manual states this. [S99]"),
    )

    result = generator.generate("What does the manual state?")

    assert "[S99]" in result.answer
    assert "[S1]" in result.cited_answer
    assert "motor_manual.pdf" in result.cited_answer
