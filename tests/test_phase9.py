import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.models import Base
from database.repository import (
    create_machine,
    delete_machine,
    get_machine,
    list_machines,
    list_machines_by_status,
    update_machine,
)


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    with TestingSession() as db_session:
        yield db_session
    Base.metadata.drop_all(engine)
    engine.dispose()


def add_machine(session, machine_id="M-01", **overrides):
    data = {
        "machine_id": machine_id,
        "name": "Industrial Motor",
        "type": "Motor",
        "manufacturer": "Example Manufacturer",
        "location": "Factory A",
        "status": "ONLINE",
        "health_score": 95.0,
    }
    data.update(overrides)
    return create_machine(session, **data)


def test_create_and_get_machine(session):
    add_machine(session)
    machine = get_machine(session, "M-01")
    assert machine is not None
    assert machine.name == "Industrial Motor"
    assert machine.status == "ONLINE"


def test_list_machines(session):
    add_machine(session, "M-02")
    add_machine(session, "M-01")
    assert [m.machine_id for m in list_machines(session)] == ["M-01", "M-02"]


def test_update_machine(session):
    add_machine(session)
    updated = update_machine(
        session, "M-01", name="Updated Motor",
        status="MAINTENANCE", health_score=80.0,
    )
    assert updated is not None
    assert updated.name == "Updated Motor"
    assert updated.status == "MAINTENANCE"
    assert updated.health_score == 80.0


def test_update_unknown_machine(session):
    assert update_machine(session, "UNKNOWN", name="Motor") is None


def test_update_rejects_invalid_health_score(session):
    add_machine(session)
    with pytest.raises(ValueError):
        update_machine(session, "M-01", health_score=150)
    assert get_machine(session, "M-01").health_score == 95.0


def test_update_rejects_unknown_fields(session):
    add_machine(session)
    with pytest.raises(ValueError):
        update_machine(session, "M-01", unknown_field="value")


def test_list_machines_by_status(session):
    add_machine(session, "M-01", status="ONLINE")
    add_machine(session, "M-02", status="OFFLINE")
    assert [m.machine_id for m in list_machines_by_status(session, "ONLINE")] == ["M-01"]


def test_delete_machine(session):
    add_machine(session)
    assert delete_machine(session, "M-01") is True
    assert get_machine(session, "M-01") is None


def test_delete_unknown_machine(session):
    assert delete_machine(session, "UNKNOWN") is False


def test_update_rejects_empty_name(session):
    add_machine(session)
    with pytest.raises(ValueError):
        update_machine(session, "M-01", name="   ")
