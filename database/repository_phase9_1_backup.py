from datetime import date, datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import Document, ErrorCode, Machine, MaintenanceRecord, SensorReading


def create_machine(session: Session, **data) -> Machine:
    machine = Machine(**data)
    session.add(machine)
    session.commit()
    session.refresh(machine)
    return machine


def get_machine(session: Session, machine_id: str) -> Optional[Machine]:
    return session.scalar(select(Machine).where(Machine.machine_id == machine_id))


def list_machines(session: Session) -> list[Machine]:
    return list(session.scalars(select(Machine).order_by(Machine.machine_id)))


def create_error_code(session: Session, **data) -> ErrorCode:
    error_code = ErrorCode(**data)
    session.add(error_code)
    session.commit()
    session.refresh(error_code)
    return error_code


def find_error_code(session: Session, error_code: str) -> Optional[ErrorCode]:
    return session.scalar(select(ErrorCode).where(ErrorCode.error_code == error_code))


def create_maintenance_record(session: Session, **data) -> MaintenanceRecord:
    record = MaintenanceRecord(**data)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def get_maintenance_history(session: Session, machine_id: str) -> list[MaintenanceRecord]:
    statement = (
        select(MaintenanceRecord)
        .where(MaintenanceRecord.machine_id == machine_id)
        .order_by(MaintenanceRecord.date.desc())
    )
    return list(session.scalars(statement))


def create_sensor_reading(session: Session, **data) -> SensorReading:
    reading = SensorReading(**data)
    session.add(reading)
    session.commit()
    session.refresh(reading)
    return reading


def get_sensor_readings(
    session: Session,
    machine_id: str,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
) -> list[SensorReading]:
    statement = select(SensorReading).where(SensorReading.machine_id == machine_id)
    if start is not None:
        statement = statement.where(SensorReading.timestamp >= start)
    if end is not None:
        statement = statement.where(SensorReading.timestamp <= end)
    statement = statement.order_by(SensorReading.timestamp)
    return list(session.scalars(statement))


def create_document(session: Session, **data) -> Document:
    document = Document(**data)
    session.add(document)
    session.commit()
    session.refresh(document)
    return document


def list_documents(session: Session) -> list[Document]:
    return list(session.scalars(select(Document).order_by(Document.upload_date.desc())))


def update_machine(session: Session, machine_id: str, **updates) -> Optional[Machine]:
    """Update an existing machine using validated fields."""
    machine = get_machine(session, machine_id)
    if machine is None:
        return None

    allowed_fields = {
        "name", "type", "manufacturer", "model", "location",
        "installation_date", "status", "health_score", "last_maintenance",
    }
    invalid_fields = set(updates) - allowed_fields
    if invalid_fields:
        raise ValueError(
            f"Unsupported machine fields: {', '.join(sorted(invalid_fields))}"
        )

    if "name" in updates and (
        not isinstance(updates["name"], str) or not updates["name"].strip()
    ):
        raise ValueError("Machine name must be a non-empty string.")

    if "type" in updates and (
        not isinstance(updates["type"], str) or not updates["type"].strip()
    ):
        raise ValueError("Machine type must be a non-empty string.")

    if "status" in updates and (
        not isinstance(updates["status"], str) or not updates["status"].strip()
    ):
        raise ValueError("Machine status must be a non-empty string.")

    if "health_score" in updates:
        score = updates["health_score"]
        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not 0 <= score <= 100
        ):
            raise ValueError("Health score must be between 0 and 100.")

    try:
        for field, value in updates.items():
            setattr(machine, field, value)
        session.commit()
        session.refresh(machine)
        return machine
    except Exception:
        session.rollback()
        raise


def delete_machine(session: Session, machine_id: str) -> bool:
    """Delete a machine by ID. Returns False when no machine exists."""
    machine = get_machine(session, machine_id)
    if machine is None:
        return False

    try:
        session.delete(machine)
        session.commit()
        return True
    except Exception:
        session.rollback()
        raise


def list_machines_by_status(session: Session, status: str) -> list[Machine]:
    """Return machines matching a status, ordered by machine ID."""
    if not isinstance(status, str) or not status.strip():
        raise ValueError("Status must be a non-empty string.")

    statement = (
        select(Machine)
        .where(Machine.status == status.strip())
        .order_by(Machine.machine_id)
    )
    return list(session.scalars(statement))
