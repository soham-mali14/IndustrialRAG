from types import SimpleNamespace
from analytics.anomaly_detection import detect_anomalies
from analytics.predictive_maintenance import estimate_trend
from sensors.simulator import generate_sample
from services.recommendations import recommend

def test_sensor_simulator_generates_values():
    sample=generate_sample("motor",seed=7)
    assert sample.temperature > 0
    assert sample.voltage > 0

def test_anomaly_detection_flags_high_temperature():
    reading=SimpleNamespace(temperature=95,vibration=1,current=2,voltage=230,pressure=2)
    found=detect_anomalies(reading)
    assert any(x.metric=="temperature" and x.severity=="critical" for x in found)

def test_recommendations_are_explainable():
    reading=SimpleNamespace(temperature=80,vibration=1,current=2,voltage=230,pressure=2)
    actions=recommend(detect_anomalies(reading))
    assert actions and "OEM manual" in actions[0]["source"]

def test_predictive_trend_direction():
    result=estimate_trend([10,11,12,13])
    assert result["direction"]=="increasing"
    assert result["next_estimate"] > 13

def test_predictive_trend_requires_data():
    assert estimate_trend([1,2])["status"]=="insufficient_data"
