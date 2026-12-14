from types import SimpleNamespace

from rag.generator import RAGGenerator


class FakePipeline:
    def __init__(self):
        self.kwargs = None

    def run(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            query=kwargs["query"],
            context="Machine-specific context",
            retrieved_chunks=[],
        )


class FakeLLM:
    def generate(self, prompt):
        return SimpleNamespace(
            text="Test response",
            model="test-model",
            provider="mock",
        )


def test_generator_passes_machine_id():
    pipeline = FakePipeline()
    generator = RAGGenerator(pipeline, FakeLLM())

    generator.generate(
        "Why is the motor overheating?",
        machine_id="M001",
    )

    assert pipeline.kwargs["machine_id"] == "M001"


def test_generator_supports_no_machine_filter():
    pipeline = FakePipeline()
    generator = RAGGenerator(pipeline, FakeLLM())

    generator.generate("What is industrial maintenance?")

    assert pipeline.kwargs.get("machine_id") is None


def test_generator_preserves_machine_id_and_top_k():
    pipeline = FakePipeline()
    generator = RAGGenerator(pipeline, FakeLLM())

    generator.generate(
        "Explain motor vibration",
        top_k=3,
        machine_id="M002",
    )

    assert pipeline.kwargs["machine_id"] == "M002"
    assert pipeline.kwargs["top_k"] == 3
