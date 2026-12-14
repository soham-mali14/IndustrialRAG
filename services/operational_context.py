"""Build machine-scoped operational context from SQLite for RAG prompts.

Operational records are database evidence, not document citations. They are
included only when the caller explicitly selects a registered machine.
"""
from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from database.models import AnomalyAlert, Machine, MaintenanceRecord, SensorReading
from analytics.predictive_maintenance import assess_machine


def _fmt(value, suffix=""):
    return "not recorded" if value is None else f"{value}{suffix}"


def build_operational_context(
    session: Session,
    machine_id: str,
    *,
    sensor_limit: int = 10,
    maintenance_limit: int = 10,
    alert_limit: int = 10,
) -> str:
    """Return recent sensor, maintenance and alert evidence for one machine."""
    if not isinstance(machine_id, str) or not machine_id.strip():
        raise ValueError("A specific machine_id is required for operational context.")
    machine_id = machine_id.strip()

    machine = session.scalar(select(Machine).where(Machine.machine_id == machine_id))
    if machine is None:
        raise ValueError(f"Unknown machine_id: {machine_id}")

    # Fetch newest-first for display, then restore chronological order for trend analysis.
    newest = list(session.scalars(
        select(SensorReading)
        .where(SensorReading.machine_id == machine_id)
        .order_by(desc(SensorReading.timestamp), desc(SensorReading.id))
        .limit(sensor_limit)
    ))
    readings = list(reversed(newest))

    maintenance = list(session.scalars(
        select(MaintenanceRecord)
        .where(MaintenanceRecord.machine_id == machine_id)
        .order_by(desc(MaintenanceRecord.date), desc(MaintenanceRecord.id))
        .limit(maintenance_limit)
    ))
    alerts = list(session.scalars(
        select(AnomalyAlert)
        .where(AnomalyAlert.machine_id == machine_id)
        .order_by(desc(AnomalyAlert.timestamp), desc(AnomalyAlert.id))
        .limit(alert_limit)
    ))

    lines = [
        "OPERATIONAL DATABASE CONTEXT (machine-scoped; not a PDF citation)",
        f"Machine: {machine.machine_id} | Name: {machine.name} | Type: {machine.type} | Status: {machine.status}",
        "Sensor readings (latest first):",
    ]
    if readings:
        for row in reversed(readings):
            lines.append(
                f"- {row.timestamp.isoformat(sep=' ')}: "
                f"temperature={_fmt(row.temperature, ' °C')}; "
                f"vibration={_fmt(row.vibration)}; pressure={_fmt(row.pressure)}; "
                f"current={_fmt(row.current, ' A')}; voltage={_fmt(row.voltage, ' V')}; "
                f"rpm={_fmt(row.rpm)}; humidity={_fmt(row.humidity, '%')}"
            )
        trends = assess_machine(readings)
        lines.append("Simple recent trend estimates (not certified failure predictions):")
        for metric, result in trends.items():
            if result.get("status") == "estimated":
                lines.append(
                    f"- {metric}: {result.get('direction')}; "
                    f"slope/sample={result.get('slope_per_sample')}; "
                    f"next estimate={result.get('next_estimate')}"
                )
            else:
                lines.append(f"- {metric}: insufficient data for trend estimate")
    else:
        lines.append("- No sensor readings are recorded for this machine.")

    lines.append("Maintenance history (latest first):")
    if maintenance:
        for row in maintenance:
            lines.append(
                f"- Date={row.date}; type={row.maintenance_type}; technician={_fmt(row.technician)}; "
                f"issue={_fmt(row.issue)}; action={_fmt(row.action_taken)}; "
                f"parts={_fmt(row.parts_replaced)}; downtime={_fmt(row.downtime, ' hours')}; "
                f"cost={_fmt(row.cost)}; notes={_fmt(row.notes)}"
            )
    else:
        lines.append("- No maintenance records are recorded for this machine.")

    lines.append("Recent persisted anomaly alerts (latest first):")
    if alerts:
        for alert in alerts:
            lines.append(
                f"- {alert.timestamp.isoformat(sep=' ')} | {alert.severity} | {alert.metric}="
                f"{alert.value} | threshold={alert.threshold} | {alert.message}"
            )
    else:
        lines.append("- No anomaly alerts are recorded for this machine.")

    lines.append(
        "Interpretation rules: treat sensor values and maintenance entries as recorded evidence; "
        "do not invent missing values. Thresholds and alerts are demonstration rules, not OEM limits. "
        "Clearly separate observed facts, possible explanations, and recommended checks. "
        "Never issue machine-control instructions."
    )
    return "\n".join(lines)
