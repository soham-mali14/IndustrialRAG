from datetime import date, datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, Machine, MaintenanceRecord, SensorReading
from services.machine_health import get_machine_health


def make_session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, future=True)
    return engine, factory


def test_machine_health_reports_critical_warning_healthy_and_no_data():
    engine, factory = make_session()
    try:
        with factory() as session:
            session.add_all([
                Machine(machine_id="M001", name="Motor", type="Motor"),
                Machine(machine_id="M002", name="Pump", type="Pump"),
                Machine(machine_id="M003", name="Fan", type="Fan"),
                Machine(machine_id="M004", name="Compressor", type="Compressor"),
            ])
            session.flush()
            session.add_all([
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 1), temperature=95,
                              vibration=2, current=4, voltage=230, pressure=3),
                SensorReading(machine_id="M002", timestamp=datetime(2026, 1, 1), temperature=80,
                              vibration=2, current=4, voltage=230, pressure=3),
                SensorReading(machine_id="M003", timestamp=datetime(2026, 1, 1), temperature=40,
                              vibration=2, current=4, voltage=230, pressure=3),
            ])
            session.add(MaintenanceRecord(machine_id="M001", date=date(2026, 1, 2),
                                          maintenance_type="corrective", downtime=1, cost=10))
            session.commit()

            results = {row["machine_id"]: row for row in get_machine_health(session)}
            assert results["M001"]["health_status"] == "CRITICAL"
            assert results["M001"]["health_score"] == 55
            assert results["M001"]["maintenance_count"] == 1
            assert results["M001"]["last_maintenance"] == date(2026, 1, 2)
            assert results["M002"]["health_status"] == "WARNING"
            assert results["M003"]["health_status"] == "HEALTHY"
            assert results["M004"]["health_status"] == "NO DATA"
            assert results["M004"]["health_score"] is None
    finally:
        engine.dispose()


def test_machine_health_uses_latest_reading_and_keeps_machine_data_separate():
    engine, factory = make_session()
    try:
        with factory() as session:
            session.add_all([
                Machine(machine_id="M001", name="Motor", type="Motor"),
                Machine(machine_id="M002", name="Pump", type="Pump"),
            ])
            session.flush()
            session.add_all([
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 1), temperature=95),
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 2), temperature=40),
                SensorReading(machine_id="M002", timestamp=datetime(2026, 1, 2), temperature=95),
            ])
            session.commit()
            results = {row["machine_id"]: row for row in get_machine_health(session)}
            assert results["M001"]["health_status"] == "HEALTHY"
            assert results["M001"]["latest_reading"]["temperature"] == 40
            assert results["M002"]["health_status"] == "CRITICAL"
    finally:
        engine.dispose()
