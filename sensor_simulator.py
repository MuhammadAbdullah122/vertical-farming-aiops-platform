import time
import json
import random
import paho.mqtt.client as mqtt

BROKER = "localhost"
PORT = 1883
TOPIC = "farm/zone_a/rack_01/telemetry"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="plc_rack_01")
client.connect(BROKER, PORT, 60)

cycle = 0
print("🌱 Virtual Vertical Farm PLC Simulator Started... Publishing to MQTT.")

try:
    while True:
        cycle += 1
        # Normal optimal operating values for Butterhead Lettuce
        temp_c = round(random.uniform(20.5, 22.5), 2)
        humidity = round(random.uniform(62.0, 68.0), 2)
        co2_ppm = random.randint(950, 1080)
        ph = round(random.uniform(5.7, 6.0), 2)
        ec_ms = round(random.uniform(1.4, 1.6), 2)

        # Every 10th cycle, inject a realistic anomaly (High Temp / VPD Spike or pH Drift)
        if cycle % 10 == 0:
            temp_c = 27.8  # Heat spike anomaly
            humidity = 42.0
            print(f"⚠️  [INJECTED ANOMALY] Cycle {cycle}: Heat & VPD Spike simulated!")

        # Calculate Vapor Pressure Deficit (VPD in kPa)
        svp = 0.61078 * (2.71828 ** ((17.27 * temp_c) / (temp_c + 237.3)))
        vpd_kpa = round(svp * (1 - (humidity / 100.0)), 2)

        payload = {
            "farm_id": "karachi_urban_01",
            "zone": "zone_a",
            "rack": "rack_01",
            "timestamp": int(time.time()),
            "metrics": {
                "temp_c": temp_c,
                "humidity_pct": humidity,
                "vpd_kpa": vpd_kpa,
                "co2_ppm": co2_ppm,
                "water_ph": ph,
                "water_ec_ms": ec_ms
            }
        }

        client.publish(TOPIC, json.dumps(payload))
        print(f"📡 Sent [Cycle {cycle}]: Temp={temp_c}°C | VPD={vpd_kpa} kPa | pH={ph} | EC={ec_ms}")
        time.sleep(2)

except KeyboardInterrupt:
    print("\n🛑 Simulator stopped.")
    client.disconnect()