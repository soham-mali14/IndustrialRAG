"""Phase 8: searchable industrial error-code catalog.

This deterministic service is deliberately separate from the SQLAlchemy
database model in Phase 2. It is useful for initial lookup/search and can be
connected to persistence in the later machine-management phase.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable, Optional


@dataclass(frozen=True)
class ErrorCodeRecord:
    code: str
    title: str
    description: str
    severity: str
    probable_causes: tuple[str, ...] = ()
    recommended_actions: tuple[str, ...] = ()
    machine_type: Optional[str] = None

    def to_dict(self) -> dict:
        result = asdict(self)
        result["probable_causes"] = list(self.probable_causes)
        result["recommended_actions"] = list(self.recommended_actions)
        return result


class ErrorCodeNotFoundError(LookupError):
    """Raised when a requested industrial error code is not in the catalog."""


class ErrorCodeService:
    def __init__(self, error_codes: Optional[Iterable[ErrorCodeRecord]] = None) -> None:
        self._codes: dict[str, ErrorCodeRecord] = {}
        for item in (default_error_codes() if error_codes is None else error_codes):
            self.add(item)

    def add(self, error_code: ErrorCodeRecord) -> None:
        code = self._normalize(error_code.code)
        if not code:
            raise ValueError("Error code cannot be empty.")
        if not error_code.title.strip():
            raise ValueError("Error-code title cannot be empty.")
        if not error_code.description.strip():
            raise ValueError("Error-code description cannot be empty.")
        severity = error_code.severity.strip().lower()
        if severity not in {"low", "medium", "high", "critical"}:
            raise ValueError("Severity must be low, medium, high, or critical.")
        self._codes[code] = ErrorCodeRecord(
            code=code,
            title=error_code.title.strip(),
            description=error_code.description.strip(),
            severity=severity,
            probable_causes=tuple(error_code.probable_causes),
            recommended_actions=tuple(error_code.recommended_actions),
            machine_type=(error_code.machine_type.strip().lower()
                          if error_code.machine_type else None),
        )

    def get(self, code: str) -> ErrorCodeRecord:
        normalized = self._normalize(code)
        if not normalized:
            raise ValueError("Error code cannot be empty.")
        try:
            return self._codes[normalized]
        except KeyError as exc:
            raise ErrorCodeNotFoundError(
                f"Industrial error code '{normalized}' was not found."
            ) from exc

    def find(
        self,
        query: str = "",
        severity: Optional[str] = None,
        machine_type: Optional[str] = None,
    ) -> list[ErrorCodeRecord]:
        query = (query or "").strip().lower()
        severity = (severity or "").strip().lower()
        machine_type = (machine_type or "").strip().lower()
        results = []
        for item in self._codes.values():
            searchable = " ".join((
                item.code, item.title, item.description,
                *item.probable_causes, *item.recommended_actions,
                item.machine_type or "",
            )).lower()
            if query and query not in searchable:
                continue
            if severity and item.severity != severity:
                continue
            if machine_type and (item.machine_type or "") != machine_type:
                continue
            results.append(item)
        return sorted(results, key=lambda item: item.code)

    def all(self) -> list[ErrorCodeRecord]:
        return sorted(self._codes.values(), key=lambda item: item.code)

    @staticmethod
    def _normalize(code: str) -> str:
        return str(code or "").strip().upper()


def default_error_codes() -> list[ErrorCodeRecord]:
    # Demonstration examples only; verify all machine-specific guidance against
    # the relevant manufacturer's official manual before real-world use.
    return [
        ErrorCodeRecord(
            code="E001",
            title="Overtemperature",
            description="Machine temperature is above the configured safe limit.",
            severity="high",
            probable_causes=("Cooling failure", "Blocked airflow", "Excessive load"),
            recommended_actions=(
                "Follow the machine's shutdown and isolation procedure.",
                "Check the cooling system and airflow after the machine is made safe.",
                "Inspect the load and consult the manufacturer's manual.",
            ),
            machine_type="motor",
        ),
        ErrorCodeRecord(
            code="E002",
            title="Low Pressure",
            description="Measured pressure is below the configured operating range.",
            severity="medium",
            probable_causes=("Leakage", "Pump issue", "Insufficient supply"),
            recommended_actions=(
                "Follow site safety procedures before inspecting the system.",
                "Inspect for leakage and check pump operation.",
                "Verify the incoming supply against the manufacturer's manual.",
            ),
            machine_type="pump",
        ),
        ErrorCodeRecord(
            code="E003",
            title="Sensor Communication Fault",
            description="A machine sensor is not communicating with the controller.",
            severity="high",
            probable_causes=("Loose connection", "Cable fault", "Sensor power loss"),
            recommended_actions=(
                "Isolate equipment before checking wiring.",
                "Verify sensor power and cable connections.",
                "Check the configured communication interface.",
            ),
            machine_type="sensor",
        ),
    ]
