IndustrialRAG Phase 9.1 update patch

Files:
- database/repository.py: complete replacement preserving existing repository functions and adding machine update/delete/status filtering.
- tests/test_phase9.py: 10 tests using an in-memory SQLite database.

Install:
1. Back up D:\IndustrialRAG_Phase8\database\repository.py.
2. Extract this ZIP into D:\IndustrialRAG_Phase8 and allow the repository.py file to be replaced.
3. Run:
   .\.venv\Scripts\python.exe -m pytest tests/test_phase9.py -v
4. Then run the full suite:
   .\.venv\Scripts\python.exe -m pytest -q

This is a patch ZIP, not the complete project. It uses your existing database/models.py, config/settings.py, and installed dependencies.
