from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, Machine, SensorReading
from services.machine_comparison import compare_machines


def test_comparison_ranks_critical_before_warning_healthy_and_no_data():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, future=True)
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
            session.commit()
            results = compare_machines(session)
            assert [r["machine_id"] for r in results] == ["M001", "M002", "M003", "M004"]
            assert [r["priority_rank"] for r in results] == [1, 2, 3, 4]
            assert results[0]["maintenance_priority"] == "IMMEDIATE ATTENTION"
            assert results[1]["maintenance_priority"] == "HIGH"
            assert results[2]["maintenance_priority"] == "ROUTINE"
            assert results[3]["maintenance_priority"] == "NO DATA"
    finally:
        engine.dispose()


def test_comparison_uses_latest_reading_for_each_machine():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, future=True)
    try:
        with factory() as session:
            session.add(Machine(machine_id="M001", name="Motor", type="Motor"))
            session.flush()
            session.add_all([
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 1), temperature=95),
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 2), temperature=40),
            ])
            session.commit()
            result = compare_machines(session)[0]
            assert result["health_status"] == "HEALTHY"
            assert result["latest_reading"]["temperature"] == 40
    finally:
        engine.dispose()


def test_priority_uses_alert_frequency_trends_and_maintenance_history():
    from datetime import date
    from database.models import AnomalyAlert, MaintenanceRecord

    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, future=True)
    try:
        with factory() as session:
            session.add_all([
                Machine(machine_id="M001", name="Motor", type="Motor"),
                Machine(machine_id="M002", name="Pump", type="Pump"),
            ])
            session.flush()
            session.add_all([
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 1), temperature=40, vibration=1, current=4),
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 2), temperature=50, vibration=2, current=5),
                SensorReading(machine_id="M001", timestamp=datetime(2026, 1, 3), temperature=60, vibration=3, current=6),
                SensorReading(machine_id="M002", timestamp=datetime(2026, 1, 3), temperature=40, vibration=1, current=4),
            ])
            session.add_all([
                AnomalyAlert(machine_id="M001", timestamp=datetime(2026, 1, 2), severity="critical",
                             metric="temperature", value=95, threshold=90, message="demo critical"),
                AnomalyAlert(machine_id="M001", timestamp=datetime(2026, 1, 3), severity="critical",
                             metric="vibration", value=9, threshold=8, message="demo critical"),
                MaintenanceRecord(machine_id="M001", date=date(2026, 1, 3), maintenance_type="corrective",
                                  downtime=2, cost=100),
            ])
            session.commit()
            results = compare_machines(session)
            assert results[0]["machine_id"] == "M001"
            assert results[0]["priority_score"] > results[1]["priority_score"]
            assert results[0]["recent_critical_alerts"] == 2
            assert results[0]["recent_corrective_maintenance"] == 1
            assert "temperature" in results[0]["worsening_trends"]
            assert any("critical alert" in reason for reason in results[0]["priority_reasons"])
    finally:
        engine.dispose()


def test_no_data_machine_has_no_numeric_priority_score():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, future=True)
    try:
        with factory() as session:
            session.add(Machine(machine_id="M001", name="Motor", type="Motor"))
            session.commit()
            result = compare_machines(session)[0]
            assert result["health_status"] == "NO DATA"
            assert result["priority_score"] is None
            assert result["maintenance_priority"] == "NO DATA"
    finally:
        engine.dispose()
