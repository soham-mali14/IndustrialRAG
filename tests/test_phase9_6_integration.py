
import pytest

from rag.pipeline import RAGPipeline


@pytest.mark.parametrize("machine_id", ["M001", "M002"])
def test_registered_machine_retrieves_only_its_documents(machine_id):
    pipeline = RAGPipeline()

    result = pipeline.run(
        "What are common causes of overheating?",
        machine_id=machine_id,
    )

    assert result.machine_id == machine_id
    assert all(
        chunk.get("machine_id") == machine_id
        for chunk in result.retrieved_chunks
    )
    assert all(
        source.get("machine_id") == machine_id
        for source in result.sources
    )


def test_unknown_machine_is_rejected():
    pipeline = RAGPipeline()

    with pytest.raises(ValueError, match="Unknown machine_id"):
        pipeline.run(
            "What are common causes of overheating?",
            machine_id="UNKNOWN",
        )


def test_general_query_does_not_require_machine_id():
    pipeline = RAGPipeline()

    result = pipeline.run(
        "What are common causes of overheating?",
    )

    assert result.machine_id is None
