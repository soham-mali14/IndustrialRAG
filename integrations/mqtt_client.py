"""Optional MQTT publishing/subscription adapter (paho-mqtt)."""
import json
import os

class MQTTUnavailable(RuntimeError): pass

class MQTTService:
    def __init__(self, host=None, port=None, client_id="industrialrag"):
        self.host=host or os.getenv("MQTT_HOST","localhost")
        self.port=int(port or os.getenv("MQTT_PORT","1883"))
        self.client_id=client_id
        self.client=None

    def connect(self):
        try:
            import paho.mqtt.client as mqtt
        except ImportError as exc:
            raise MQTTUnavailable("Install paho-mqtt to enable MQTT integration.") from exc
        try:
            self.client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=self.client_id)
        except (AttributeError, TypeError):
            self.client=mqtt.Client(client_id=self.client_id)
        self.client.connect(self.host,self.port,keepalive=30)
        self.client.loop_start()
        return True

    def publish_reading(self, machine_id, reading, topic_prefix="industrialrag"):
        if self.client is None: raise MQTTUnavailable("Connect MQTTService before publishing.")
        payload={k:getattr(reading,k,None) for k in
                 ("timestamp","temperature","vibration","pressure","current","voltage","rpm","humidity")}
        if payload["timestamp"] is not None: payload["timestamp"]=payload["timestamp"].isoformat()
        info=self.client.publish(f"{topic_prefix}/machines/{machine_id}/sensors",json.dumps(payload),qos=1)
        info.wait_for_publish(timeout=5)
        if info.rc != 0: raise MQTTUnavailable(f"MQTT publish failed with code {info.rc}")
        return True

    def close(self):
        if self.client:
            self.client.loop_stop(); self.client.disconnect(); self.client=None
