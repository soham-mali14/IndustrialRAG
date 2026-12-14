# IndustrialRAG consolidated roadmap — Phases 11–22

This roadmap records the implemented local demonstration workflows and their limits.

| Phase | Feature | Package status |
|---|---|---|
| 11 | Real LLM integration and database-aware RAG context | Implemented; Ollama must be installed/running locally |
| 12 | Maintenance management and multi-machine health/comparison | Implemented; Phases 12.1–12.5 included |
| 12.3 | Intelligent maintenance priority ranking | Implemented using explainable demo heuristics |
| 12.4 | Priority explanations in dashboard | Implemented |
| 12.5 | Focused regression tests | Implemented; 20 targeted tests passed in build environment |
| 13 | Synthetic sensor simulator | Implemented; generated data is not live telemetry |
| 14 | MQTT integration | Optional publisher; requires separate broker |
| 15 | Anomaly detection | Explainable demo thresholds and persisted alerts |
| 16 | Predictive maintenance | Simple trend estimates only; not a trained failure/RUL model |
| 17 | AI/rule-based maintenance recommendations | Implemented as transparent decision support; verify against OEM manuals |
| 18 | Conversation memory | SQLite-backed conversation messages |
| 19 | Dashboard integration | Streamlit workflows included |
| 20 | Testing | Focused tests pass; complete RAG suite requires local FAISS dependencies |
| 21 | Documentation | Setup, configuration, use, limitations and update instructions included |
| 22 | Final verification | Compile and focused tests passed here; run full tests and live integrations on the target Windows PC |

## Verification caveat

In the build environment, `python -m compileall -q .` succeeded and the focused test command passed 20 tests. A full `pytest -q` collection could not complete because this environment does not have `faiss` installed (`ModuleNotFoundError: faiss`). This is an environment dependency limitation, not a passing full-suite result. On the user's Windows virtual environment, install the requirements and run `python -m pytest -q`. Ollama and MQTT require their own local services.

## Safety and deployment boundary

All health and priority scores are demonstration decision-support heuristics. Thresholds must be validated against OEM specifications and plant operating conditions. Synthetic readings are not real sensor measurements. Trend estimates are not certified failure predictions or Remaining Useful Life estimates. The application is not an industrial control system and must not be used to issue machine-control commands.
