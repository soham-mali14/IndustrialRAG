from types import SimpleNamespace

import pytest

from config.settings import DEFAULT_TOP_K
from rag.generator import RAGGenerator


class FakePipeline:
    def __init__(self):
        self.kwargs = None

    def run(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            query=kwargs["query"],
            context="",
            retrieved_chunks=[],
        )


class FakeLLM:
    def generate(self, prompt):
        return SimpleNamespace(
            text="No relevant information was retrieved.",
            model="test-model",
            provider="test-provider",
        )


def test_generator_uses_default_top_k_when_omitted():
    pipeline = FakePipeline()
    generator = RAGGenerator(pipeline=pipeline, llm=FakeLLM())

    generator.generate("What causes overheating?")

    assert pipeline.kwargs["top_k"] == DEFAULT_TOP_K


@pytest.mark.parametrize("invalid_top_k", [0, -1])
def test_generator_rejects_invalid_top_k(invalid_top_k):
    pipeline = FakePipeline()
    generator = RAGGenerator(pipeline=pipeline, llm=FakeLLM())

    with pytest.raises(ValueError, match="top_k"):
        generator.generate(
            "What causes overheating?",
            top_k=invalid_top_k,
        )


def test_generator_rejects_blank_query():
    pipeline = FakePipeline()
    generator = RAGGenerator(pipeline=pipeline, llm=FakeLLM())

    with pytest.raises(ValueError, match="Query cannot be empty"):
        generator.generate("   ")
