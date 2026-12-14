"""Maintenance record operations and basic summaries."""
from datetime import date
from database.models import MaintenanceRecord
from database.repository import create_maintenance_record, get_maintenance_history

ALLOWED_TYPES = {"preventive", "corrective", "inspection", "emergency", "other"}

def add_record(session, *, machine_id: str, maintenance_type: str, date_value=None,
               technician=None, issue=None, action_taken=None, parts_replaced=None,
               downtime=0.0, cost=0.0, notes=None):
    if not machine_id or not machine_id.strip():
        raise ValueError("machine_id is required")
    kind = (maintenance_type or "").strip().lower()
    if kind not in ALLOWED_TYPES:
        raise ValueError(f"maintenance_type must be one of: {', '.join(sorted(ALLOWED_TYPES))}")
    for label, value in (("downtime", downtime), ("cost", cost)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"{label} must be a non-negative number")
    return create_maintenance_record(
        session, machine_id=machine_id.strip(), date=date_value or date.today(),
        technician=technician, maintenance_type=kind, issue=issue,
        action_taken=action_taken, parts_replaced=parts_replaced,
        downtime=float(downtime), cost=float(cost), notes=notes)

def history(session, machine_id: str):
    return get_maintenance_history(session, machine_id)

def summary(records):
    records=list(records)
    return {"records":len(records), "total_downtime_hours":round(sum(x.downtime or 0 for x in records),2),
            "total_cost":round(sum(x.cost or 0 for x in records),2),
            "preventive_count":sum(x.maintenance_type=="preventive" for x in records)}
