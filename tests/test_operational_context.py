from datetime import date, datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, Machine, MaintenanceRecord, SensorReading, AnomalyAlert
from services.operational_context import build_operational_context


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, future=True)
    with factory() as db:
        db.add_all([
            Machine(machine_id="M001", name="Motor", type="Motor"),
            Machine(machine_id="M002", name="Pump", type="Pump"),
        ])
        db.flush()
        db.add_all([
            SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 1), temperature=86.0,
                          vibration=7.0, pressure=0.4, current=13.0, voltage=230.0, rpm=1500.0),
            SensorReading(machine_id="M002", timestamp=datetime(2026, 1, 1), temperature=45.0,
                          vibration=2.0, pressure=3.0, current=4.0, voltage=230.0, rpm=1500.0),
        ])
        db.add(MaintenanceRecord(machine_id="M001", date=date(2026, 1, 2),
                                 maintenance_type="preventive", issue="Bearing noise",
                                 action_taken="Lubricated bearing", downtime=1.0, cost=100.0))
        db.add(AnomalyAlert(machine_id="M001", timestamp=datetime(2026, 1, 1), severity="warning",
                            metric="temperature", value=86.0, threshold=75.0,
                            message="Temperature above demo threshold"))
        db.commit()
        yield db


def test_operational_context_contains_machine_sensor_maintenance_and_alert_data(session):
    context = build_operational_context(session, "M001")
    assert "Machine: M001" in context
    assert "temperature=86.0 °C" in context
    assert "Bearing noise" in context
    assert "Lubricated bearing" in context
    assert "Temperature above demo threshold" in context
    assert "Machine: M002" not in context


def test_operational_context_does_not_leak_other_machine_data(session):
    context = build_operational_context(session, "M002")
    assert "Machine: M002" in context
    assert "temperature=45.0 °C" in context
    assert "Bearing noise" not in context


def test_operational_context_reports_missing_records(session):
    context = build_operational_context(session, "M002")
    assert "No maintenance records are recorded" in context
    assert "No anomaly alerts are recorded" in context


def test_operational_context_rejects_unknown_machine(session):
    with pytest.raises(ValueError, match="Unknown machine_id"):
        build_operational_context(session, "M999")
