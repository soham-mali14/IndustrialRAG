from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from config.settings import DATABASE_URL


class Base(DeclarativeBase):
    """Base class for all IndustrialRAG database models."""


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(100), nullable=False)
    manufacturer: Mapped[Optional[str]] = mapped_column(String(100))
    model: Mapped[Optional[str]] = mapped_column(String(100))
    location: Mapped[Optional[str]] = mapped_column(String(150))
    installation_date: Mapped[Optional[date]] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(30), default="ONLINE", nullable=False)
    health_score: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    last_maintenance: Mapped[Optional[date]] = mapped_column(Date)

    error_codes: Mapped[list["ErrorCode"]] = relationship(back_populates="machine", cascade="all, delete-orphan")
    maintenance_records: Mapped[list["MaintenanceRecord"]] = relationship(back_populates="machine", cascade="all, delete-orphan")
    sensor_readings: Mapped[list["SensorReading"]] = relationship(back_populates="machine", cascade="all, delete-orphan")


class ErrorCode(Base):
    __tablename__ = "error_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    error_code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    machine_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey("machines.machine_id", ondelete="CASCADE"), index=True
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(30), nullable=False)
    possible_causes: Mapped[Optional[str]] = mapped_column(Text)
    troubleshooting_steps: Mapped[Optional[str]] = mapped_column(Text)
    safety_precautions: Mapped[Optional[str]] = mapped_column(Text)
    source_document: Mapped[Optional[str]] = mapped_column(String(255))
    source_page: Mapped[Optional[int]] = mapped_column(Integer)

    machine: Mapped[Optional[Machine]] = relationship(back_populates="error_codes")


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[str] = mapped_column(
        ForeignKey("machines.machine_id", ondelete="CASCADE"), nullable=False, index=True
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    technician: Mapped[Optional[str]] = mapped_column(String(100))
    maintenance_type: Mapped[str] = mapped_column(String(50), nullable=False)
    issue: Mapped[Optional[str]] = mapped_column(Text)
    action_taken: Mapped[Optional[str]] = mapped_column(Text)
    parts_replaced: Mapped[Optional[str]] = mapped_column(Text)
    downtime: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    cost: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    machine: Mapped[Machine] = relationship(back_populates="maintenance_records")


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[str] = mapped_column(
        ForeignKey("machines.machine_id", ondelete="CASCADE"), nullable=False, index=True
    )
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    temperature: Mapped[Optional[float]] = mapped_column(Float)
    vibration: Mapped[Optional[float]] = mapped_column(Float)
    pressure: Mapped[Optional[float]] = mapped_column(Float)
    current: Mapped[Optional[float]] = mapped_column(Float)
    voltage: Mapped[Optional[float]] = mapped_column(Float)
    rpm: Mapped[Optional[float]] = mapped_column(Float)
    humidity: Mapped[Optional[float]] = mapped_column(Float)

    machine: Mapped[Machine] = relationship(back_populates="sensor_readings")


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    document_type: Mapped[str] = mapped_column(String(30), nullable=False)
    pages: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    chunks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    upload_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="UPLOADED", nullable=False)


engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    """Create all database tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)
