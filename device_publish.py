import json
import time
import random
from datetime import datetime, timezone

from awscrt import io, mqtt
from awsiot import mqtt_connection_builder

# ---------- AWS IoT CONFIG ----------
ENDPOINT = "a1iooar0w7vuhv-ats.iot.ap-south-1.amazonaws.com"
CLIENT_ID = "multi-device-simulator"

PATH_TO_CERT = "device-cert.pem.crt"
PATH_TO_KEY = "device-private.pem.key"
PATH_TO_ROOT = "AmazonRootCA1.pem"

TOPIC_TEMPLATE = "devices/{deviceId}/telemetry"
PUBLISH_INTERVAL_SECONDS = 60

# device fixed locations (edit as you want)
DEVICE_LOCATIONS = {
    "device-001": (13.0827, 80.2707),  # Chennai
    "device-002": (12.9716, 77.5946),  # Bengaluru
    "device-003": (19.0760, 72.8777),  # Mumbai
}

def load_device_ids_from_file(path: str = "devices.txt"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            ids = [line.strip() for line in f if line.strip()]
        if not ids:
            raise ValueError("No device IDs in file")
        print(f"Loaded device IDs from {path}: {ids}")
        return ids
    except Exception as e:
        print(f"Warning: could not load {path} ({e}); using default ['device-001']")
        return ["device-001"]

DEVICE_IDS = load_device_ids_from_file()

def build_payload(device_id: str) -> dict:
    timestamp_ms = int(time.time() * 1000)
    temperature = round(random.uniform(20.0, 30.0), 1)
    humidity = round(random.uniform(40.0, 75.0), 1)
    status = "OK" if random.random() > 0.08 else random.choice(["WARN", "ALERT"])

    # location
    lat, lon = DEVICE_LOCATIONS.get(device_id, (13.0, 80.0))

    return {
        "deviceId": device_id,
        "timestamp": timestamp_ms,
        "temperature": temperature,
        "humidity": humidity,
        "status": status,
        "latitude": lat,
        "longitude": lon,
    }

def main():
    io.init_logging(io.LogLevel.NoLogs, "aws_iot_sdk.log")

    event_loop_group = io.EventLoopGroup(1)
    host_resolver = io.DefaultHostResolver(event_loop_group)
    client_bootstrap = io.ClientBootstrap(event_loop_group, host_resolver)

    print("Creating MQTT connection...")
    mqtt_connection = mqtt_connection_builder.mtls_from_path(
        endpoint=ENDPOINT,
        cert_filepath=PATH_TO_CERT,
        pri_key_filepath=PATH_TO_KEY,
        client_bootstrap=client_bootstrap,
        ca_filepath=PATH_TO_ROOT,
        client_id=CLIENT_ID,
        clean_session=False,
        keep_alive_secs=30,
    )

    print(f"Using endpoint: {ENDPOINT}")
    print(f"Simulating devices: {', '.join(DEVICE_IDS)}")

    print("Connecting to AWS IoT...")
    mqtt_connection.connect().result()
    print("✔ Connected")

    try:
        while True:
            now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S %Z")
            print(f"\n[{now}] Publishing telemetry...")

            for device_id in DEVICE_IDS:
                payload = build_payload(device_id)
                topic = TOPIC_TEMPLATE.format(deviceId=device_id)

                print(f"Publishing to {topic}: {payload}")
                mqtt_connection.publish(
                    topic=topic,
                    payload=json.dumps(payload),
                    qos=mqtt.QoS.AT_LEAST_ONCE,
                )

            print(f"Sleeping {PUBLISH_INTERVAL_SECONDS} seconds...")
            time.sleep(PUBLISH_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nStopping publisher...")
    finally:
        mqtt_connection.disconnect().result()
        print("✔ Disconnected")

if __name__ == "__main__":
    main()
