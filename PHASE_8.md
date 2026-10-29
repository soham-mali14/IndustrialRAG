# Phase 8 — Industrial Error-Code System

## Goal
Add a deterministic service for looking up, searching, and filtering industrial
error-code examples without changing the established Phase 6/7 RAG answer API.

## Included
- `industrial/error_codes.py`: typed error-code records and catalog service.
- Case-insensitive code lookup.
- Free-text, severity, and machine-type filters.
- Input validation and a clear exception for unknown codes.
- JSON-friendly serialization with `to_dict()`.
- Focused tests in `tests/test_phase8.py`.

## Quick usage
```python
from industrial.error_codes import ErrorCodeService

catalog = ErrorCodeService()
item = catalog.get("E001")
print(item.title)
print(item.recommended_actions)

for item in catalog.find(severity="high"):
    print(item.code, item.title)
```

## Notes and safety
The built-in E001–E003 entries are illustrative examples, not official universal
manufacturer codes. Confirm code meanings and actions against the exact machine
model's manufacturer documentation and your site's approved safety procedures.
Do not use this demo catalog as the sole basis for operating, repairing, or
isolating industrial equipment.

The existing SQLAlchemy `database.models.ErrorCode` remains unchanged. Database
persistence and machine-specific association can be integrated in the later
machine-management phase.
