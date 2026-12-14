"""Safe synthetic sensor-data generator. It does not connect to machinery."""
from dataclasses import dataclass
from datetime import datetime, timezone
import random

@dataclass(frozen=True)
class SensorSample:
    timestamp: datetime
    temperature: float
    vibration: float
    pressure: float
    current: float
    voltage: float
    rpm: float
    humidity: float

def generate_sample(machine_type="motor", *, anomaly=False, seed=None):
    rng=random.Random(seed)
    kind=(machine_type or "motor").lower()
    if kind == "pump":
        temperature=rng.uniform(35,65); vibration=rng.uniform(1.0,4.0)
        pressure=rng.uniform(2.0,6.0); current=rng.uniform(3.0,9.0)
        voltage=rng.uniform(215,240); rpm=rng.uniform(1400,2900)
    else:
        temperature=rng.uniform(35,75); vibration=rng.uniform(0.5,4.5)
        pressure=rng.uniform(0.0,1.0); current=rng.uniform(2.0,12.0)
        voltage=rng.uniform(215,240); rpm=rng.uniform(1400,3000)
    if anomaly:
        temperature += rng.uniform(25,40)
        vibration += rng.uniform(5,9)
        current += rng.uniform(5,10)
    return SensorSample(datetime.now(timezone.utc).replace(tzinfo=None), round(temperature,2), round(vibration,2),
                        round(pressure,2), round(current,2), round(voltage,2),
                        round(rpm,1), round(rng.uniform(25,75),2))

def save_sample(session, machine_id, sample):
    from database.repository import create_sensor_reading
    return create_sensor_reading(session, machine_id=machine_id, timestamp=sample.timestamp,
        temperature=sample.temperature, vibration=sample.vibration, pressure=sample.pressure,
        current=sample.current, voltage=sample.voltage, rpm=sample.rpm, humidity=sample.humidity)
