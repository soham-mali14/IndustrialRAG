"""Explainable threshold-based anomaly detection for demonstration data."""
from dataclasses import dataclass

DEFAULT_THRESHOLDS = {
    "temperature": {"warning": 75.0, "critical": 90.0},
    "vibration": {"warning": 5.0, "critical": 8.0},
    "current": {"warning": 12.0, "critical": 18.0},
    "voltage": {"low_warning": 200.0, "high_warning": 250.0},
    "pressure": {"low_warning": 1.0},
}
@dataclass(frozen=True)
class Anomaly:
    metric: str
    value: float
    severity: str
    threshold: float
    message: str

def detect_anomalies(reading, thresholds=None):
    limits=thresholds or DEFAULT_THRESHOLDS
    found=[]
    for metric in ("temperature","vibration","current"):
        value=getattr(reading,metric,None)
        if value is None: continue
        rule=limits[metric]
        if value >= rule["critical"]:
            found.append(Anomaly(metric,float(value),"critical",rule["critical"],
                f"{metric.title()} is above the critical demonstration threshold."))
        elif value >= rule["warning"]:
            found.append(Anomaly(metric,float(value),"warning",rule["warning"],
                f"{metric.title()} is above the warning demonstration threshold."))
    voltage=getattr(reading,"voltage",None)
    if voltage is not None:
        if voltage < limits["voltage"]["low_warning"]:
            found.append(Anomaly("voltage",float(voltage),"warning",limits["voltage"]["low_warning"],"Voltage is below the demonstration threshold."))
        elif voltage > limits["voltage"]["high_warning"]:
            found.append(Anomaly("voltage",float(voltage),"warning",limits["voltage"]["high_warning"],"Voltage is above the demonstration threshold."))
    pressure=getattr(reading,"pressure",None)
    if pressure is not None and pressure < limits["pressure"]["low_warning"]:
        found.append(Anomaly("pressure",float(pressure),"warning",limits["pressure"]["low_warning"],"Pressure is below the demonstration threshold."))
    return found

def persist_anomalies(session, machine_id, reading):
    from database.models import AnomalyAlert
    anomalies=detect_anomalies(reading)
    rows=[]
    for a in anomalies:
        row=AnomalyAlert(machine_id=machine_id, timestamp=reading.timestamp, severity=a.severity,
            metric=a.metric, value=a.value, threshold=a.threshold, message=a.message)
        session.add(row); rows.append(row)
    if rows: session.commit()
    return rows
