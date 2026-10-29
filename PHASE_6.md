# Phase 6 — LLM Integration

## Goal

Add an LLM generation layer on top of the Phase 5 RAG retrieval pipeline while
keeping retrieval and generation as separate components.

## Components

- `rag/llm.py`
  - `OllamaLLM`: local Ollama HTTP client.
  - `MockLLM`: deterministic test/offline provider.
  - `LLMResponse` and `LLMError`.
- `rag/prompt_builder.py`
  - Builds a grounded prompt from the user query, retrieved context, and sources.
- `rag/generator.py`
  - Runs Phase 5 retrieval first and then generates the final answer.
- `tests/test_phase6.py`
  - Tests prompt construction, mock generation, and end-to-end RAG generation.

## Ollama setup

1. Install Ollama on Windows.
2. Start the Ollama service.
3. Pull a local model, for example:
   `ollama pull llama3.2`
4. Check `.env`:
   `OLLAMA_BASE_URL=http://localhost:11434`
   `OLLAMA_MODEL=llama3.2`
   `OLLAMA_TIMEOUT=120`

The Phase 6 code does not require Ollama for its automated tests because the
tests use `MockLLM`.

## Example

```python
from rag.generator import RAGGenerator
from rag.pipeline import RAGPipeline

pipeline = RAGPipeline()
generator = RAGGenerator(pipeline)
result = generator.generate("What causes motor overheating?")
print(result.answer)
print(result.sources)
```

Phase 6 intentionally does not add UI, conversation memory, industrial error
code logic, or sensor/ML functionality. Those belong to later phases.
