import pytest

from rag.generator import RAGGenerator
from rag.llm import MockLLM
from rag.prompt_builder import build_prompt


class FakePipeline:
    def run(self, query, top_k=None, similarity_threshold=0.0, max_context_characters=12000):
        return type(
            "Result",
            (),
            {
                "query": query,
                "context": "Motor temperature is monitored continuously.",
                "sources": ["motor_manual.pdf | page 3 | Temperature"],
                "retrieved_chunks": [
                    {
                        "text": "Motor temperature is monitored continuously.",
                        "metadata": {"document_name": "motor_manual.pdf", "page_number": 3},
                        "score": 0.91,
                    }
                ],
            },
        )()


def test_prompt_contains_query_context_and_sources():
    prompt = build_prompt(
        "What is monitored?",
        "Motor temperature is monitored continuously.",
        ["motor_manual.pdf | page 3 | Temperature"],
    )
    assert "What is monitored?" in prompt
    assert "Motor temperature" in prompt
    assert "motor_manual.pdf" in prompt


def test_prompt_rejects_empty_query():
    with pytest.raises(ValueError):
        build_prompt("", "context")


def test_mock_llm_is_deterministic():
    llm = MockLLM("Test response")
    result = llm.generate("Any valid prompt")
    assert result.text == "Test response"
    assert result.provider == "mock"


def test_generator_combines_rag_and_llm():
    generator = RAGGenerator(FakePipeline(), MockLLM("Temperature is monitored."))
    result = generator.generate("What is monitored?", top_k=3)
    assert result.answer == "Temperature is monitored."
    assert result.sources
    assert result.retrieved_chunks
    assert result.provider == "mock"
    assert result.model == "mock"


def test_generator_rejects_empty_query_through_pipeline():
    class RejectingPipeline:
        def run(self, query, **kwargs):
            if not query.strip():
                raise ValueError("Query cannot be empty.")
            raise AssertionError("not reached")

    generator = RAGGenerator(RejectingPipeline(), MockLLM())
    with pytest.raises(ValueError):
        generator.generate("   ")
