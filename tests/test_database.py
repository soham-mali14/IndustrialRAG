from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.models import Base, Machine
from database.repository import create_machine, get_machine, list_machines


def test_machine_repository() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, future=True)

    with session_factory() as session:
        machine = create_machine(
            session,
            machine_id="TEST-001",
            name="Test Machine",
            type="CNC",
            manufacturer="Demo Manufacturer",
            model="DM-100",
            installation_date=date(2026, 1, 1),
            status="ONLINE",
            health_score=95.0,
        )

        assert machine.machine_id == "TEST-001"
        assert get_machine(session, "TEST-001") is not None
        assert len(list_machines(session)) == 1
