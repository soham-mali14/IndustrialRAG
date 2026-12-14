"""Multi-machine comparison and explainable maintenance prioritization.

Priority points are transparent demonstration decision-support heuristics. They
are not OEM limits, a certified risk score, or a substitute for site procedures.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import desc, select

from analytics.predictive_maintenance import assess_machine
from database.models import AnomalyAlert, MaintenanceRecord, SensorReading
from services.machine_health import get_machine_health

_STATUS_ORDER = {"CRITICAL": 0, "WARNING": 1, "HEALTHY": 2, "NO DATA": 3}


def _trend_summary(readings) -> tuple[dict, list[str], int]:
    trends = assess_machine(readings) if readings else {}
    worsening: list[str] = []
    points = 0
    for metric, result in trends.items():
        if result.get("status") == "estimated" and result.get("direction") == "increasing":
            # Increasing voltage/pressure is not universally adverse; only
            # prioritize the metrics whose demo rules are upper-bound based.
            if metric in {"temperature", "vibration", "current"}:
                worsening.append(metric)
                points += 5
    return trends, worsening, min(points, 15)


def compare_machines(session) -> list[dict]:
    """Compare registered machines and rank them using current + historical evidence.

    Inputs are machine-scoped: latest sensor state, up to 10 recent readings,
    up to 10 persisted alerts, and maintenance history. The result includes
    transparent reasons so the dashboard can explain each rank.
    """
    rows = get_machine_health(session)
    enriched = []

    for row in rows:
        mid = row["machine_id"]
        readings = list(session.scalars(
            select(SensorReading)
            .where(SensorReading.machine_id == mid)
            .order_by(desc(SensorReading.timestamp), desc(SensorReading.id))
            .limit(10)
        ))
        readings.reverse()
        alerts = list(session.scalars(
            select(AnomalyAlert)
            .where(AnomalyAlert.machine_id == mid)
            .order_by(desc(AnomalyAlert.timestamp), desc(AnomalyAlert.id))
            .limit(10)
        ))
        maintenance = list(session.scalars(
            select(MaintenanceRecord)
            .where(MaintenanceRecord.machine_id == mid)
            .order_by(desc(MaintenanceRecord.date), desc(MaintenanceRecord.id))
            .limit(10)
        ))

        trends, worsening, trend_points = _trend_summary(readings)
        critical_alerts = sum(str(a.severity).lower() == "critical" for a in alerts)
        warning_alerts = sum(str(a.severity).lower() == "warning" for a in alerts)
        corrective = sum(str(m.maintenance_type).lower() in {"corrective", "emergency"} for m in maintenance)
        downtime = sum(float(m.downtime or 0) for m in maintenance)

        reasons: list[str] = []
        risk_points = 0
        if row["health_status"] == "CRITICAL":
            reasons.append("Latest sensor reading contains a critical demonstration anomaly")
        elif row["health_status"] == "WARNING":
            reasons.append("Latest sensor reading contains a warning demonstration anomaly")
        if critical_alerts:
            risk_points += min(critical_alerts * 10, 20)
            reasons.append(f"{critical_alerts} critical alert(s) in the 10 most recent saved alerts")
        if warning_alerts:
            risk_points += min(warning_alerts * 4, 8)
            reasons.append(f"{warning_alerts} warning alert(s) in the 10 most recent saved alerts")
        if worsening:
            risk_points += trend_points
            reasons.append("Increasing recent trend in: " + ", ".join(worsening))
        if corrective:
            risk_points += min(corrective * 5, 10)
            reasons.append(f"{corrective} corrective/emergency maintenance record(s) in the 10 most recent records")
        if downtime >= 8:
            risk_points += 5
            reasons.append(f"Recorded maintenance downtime totals {downtime:.1f} hours across the 10 most recent records")
        elif downtime > 0:
            reasons.append(f"Recorded maintenance downtime: {downtime:.1f} hours across the 10 most recent records")

        base_risk = int(row["priority_score"] or 0)
        priority_score = min(100, base_risk + risk_points)
        if row["health_status"] == "NO DATA":
            priority = "NO DATA"
            reasons = ["No saved sensor readings; priority cannot be assessed"]
            priority_score = None
        elif row["health_status"] == "CRITICAL":
            priority = "IMMEDIATE ATTENTION"
        elif row["health_status"] == "WARNING" or priority_score >= 35:
            priority = "HIGH"
        elif priority_score >= 15:
            priority = "MODERATE"
        else:
            priority = "ROUTINE"
        if not reasons and row["health_status"] != "NO DATA":
            reasons.append("No current anomaly or elevated historical indicator found by configured demo rules")

        row.update({
            "priority_score": priority_score,
            "maintenance_priority": priority,
            "priority_reasons": reasons,
            "trend_summary": trends,
            "worsening_trends": worsening,
            "recent_critical_alerts": critical_alerts,
            "recent_warning_alerts": warning_alerts,
            "recent_corrective_maintenance": corrective,
            "recent_downtime_hours": round(downtime, 2),
            "comparison_note": (
                "Ranked using latest sensor anomalies, recent alert frequency, sensor trends, and maintenance history. "
                "All weights are demonstration heuristics."
                if row["health_status"] != "NO DATA" else reasons[0]
            ),
        })
        enriched.append(row)

    def sort_key(row):
        score = row["health_score"]
        timestamp = row["latest_timestamp"]
        stamp = timestamp.timestamp() if timestamp is not None else float("-inf")
        risk = row["priority_score"] if row["priority_score"] is not None else -1
        return (
            _STATUS_ORDER.get(row["health_status"], 4),
            score if score is not None else float("inf"),
            -risk,
            -stamp,
            row["machine_id"],
        )

    ranked = sorted(enriched, key=sort_key)
    for index, row in enumerate(ranked, start=1):
        row["priority_rank"] = index
    return ranked
