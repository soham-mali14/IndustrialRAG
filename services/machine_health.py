"""Machine health summaries for Phase 12 multi-machine monitoring.

Scores are transparent demonstration heuristics based on the latest saved
sensor reading and the project's demonstration anomaly thresholds. They are
not OEM health ratings or safety certifications.
"""
from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from analytics.anomaly_detection import detect_anomalies
from database.models import Machine, MaintenanceRecord, SensorReading


def get_machine_health(session: Session) -> list[dict]:
    """Return one health summary per registered machine, ordered by machine ID."""
    machines = list(session.scalars(select(Machine).order_by(Machine.machine_id)))
    summaries: list[dict] = []

    for machine in machines:
        latest = session.scalar(
            select(SensorReading)
            .where(SensorReading.machine_id == machine.machine_id)
            .order_by(desc(SensorReading.timestamp), desc(SensorReading.id))
            .limit(1)
        )
        maintenance_count = len(list(session.scalars(
            select(MaintenanceRecord.id).where(
                MaintenanceRecord.machine_id == machine.machine_id
            )
        )))
        last_maintenance = session.scalar(
            select(MaintenanceRecord.date)
            .where(MaintenanceRecord.machine_id == machine.machine_id)
            .order_by(desc(MaintenanceRecord.date), desc(MaintenanceRecord.id))
            .limit(1)
        )

        if latest is None:
            status = "NO DATA"
            score = None
            anomalies = []
            priority_score = 0
        else:
            anomalies = detect_anomalies(latest)
            critical_count = sum(a.severity == "critical" for a in anomalies)
            warning_count = sum(a.severity == "warning" for a in anomalies)
            # Simple, explainable score: subtract 45 per critical and 20 per
            # warning finding, capped at zero. This is not a certified metric.
            score = max(0, 100 - (45 * critical_count) - (20 * warning_count))
            if critical_count:
                status = "CRITICAL"
            elif warning_count:
                status = "WARNING"
            else:
                status = "HEALTHY"
            priority_score = 100 - score

        summaries.append({
            "machine_id": machine.machine_id,
            "name": machine.name,
            "machine_type": machine.type,
            "registered_status": machine.status,
            "health_status": status,
            "health_score": score,
            "priority_score": priority_score,
            "latest_timestamp": latest.timestamp if latest else None,
            "latest_reading": ({
                "temperature": latest.temperature,
                "vibration": latest.vibration,
                "pressure": latest.pressure,
                "current": latest.current,
                "voltage": latest.voltage,
                "rpm": latest.rpm,
                "humidity": latest.humidity,
            } if latest else None),
            "anomalies": [
                {"metric": a.metric, "value": a.value, "severity": a.severity,
                 "threshold": a.threshold, "message": a.message}
                for a in anomalies
            ],
            "maintenance_count": maintenance_count,
            "last_maintenance": last_maintenance,
            "score_note": (
                "Demonstration score based on the latest reading and configured demo thresholds; "
                "not an OEM health rating."
            ),
        })

    return summaries
