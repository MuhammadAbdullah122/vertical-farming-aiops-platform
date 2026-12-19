import json
import sqlite3
import time
import psycopg2
import paho.mqtt.client as mqtt

MQTT_BROKER = "localhost"
SUB_TOPIC = "farm/+/+/telemetry"
CMD_TOPIC = "farm/zone_a/rack_01/plc_commands"

# Safe Operating Bounds (Bounded AI Policy)
BOUNDS = {
    "temp_c": (18.0, 24.5),
    "vpd_kpa": (0.80, 1.20),
    "water_ph": (5.5, 6.2),
    "water_ec_ms": (1.2, 1.8)
}

# Local SQLite Offline Failover Buffer
sqlite_conn = sqlite3.connect("edge_offline_buffer.db", check_same_thread=False)
sqlite_conn.execute("""
    CREATE TABLE IF NOT EXISTS offline_telemetry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        payload TEXT,
        synced INTEGER DEFAULT 0
    )
""")
sqlite_conn.commit()

def get_pg_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="vertical_farm",
            user="aiops_admin",
            password="secure_password_123",
            connect_timeout=2
        )
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS telemetry (
                    ts TIMESTAMPTZ DEFAULT NOW(),
                    rack TEXT,
                    temp_c DOUBLE PRECISION,
                    vpd_kpa DOUBLE PRECISION,
                    co2_ppm INT,
                    water_ph DOUBLE PRECISION,
                    water_ec_ms DOUBLE PRECISION
                );
            """)
            conn.commit()
        return conn
    except Exception:
        return None

pg_conn = get_pg_connection()

def evaluate_and_heal(client, data):
    m = data["metrics"]
    actions = []

    if m["temp_c"] > BOUNDS["temp_c"][1]:
        actions.append("INCREASE_HVAC_COOLING_AND_AIRFLOW")
    if m["vpd_kpa"] > BOUNDS["vpd_kpa"][1]:
        actions.append("ACTIVATE_ULTRASONIC_HUMIDIFIER")
    if not (BOUNDS["water_ph"][0] <= m["water_ph"] <= BOUNDS["water_ph"][1]):
        actions.append("TRIGGER_PH_DOSING_CORRECTION")

    if actions:
        heal_cmd = {
            "target_rack": data["rack"],
            "alert": "ENVIRONMENTAL_BOUND_BREACH",
            "detected_metrics": m,
            "self_healing_actions": actions,
            "status": "AUTO_REMEDIATED"
        }
        client.publish(CMD_TOPIC, json.dumps(heal_cmd))
        print(f"🚨 [AIOps SELF-HEAL TRIGGERED] -> {actions}")

def on_message(client, userdata, msg):
    global pg_conn
    raw_payload = msg.payload.decode()
    data = json.loads(raw_payload)
    m = data["metrics"]

    # 1. Run Real-Time Bounded AI Evaluation & Self-Healing
    evaluate_and_heal(client, data)

    # 2. Store in TimescaleDB with Automatic SQLite Offline Failover
    try:
        if pg_conn is None or pg_conn.closed:
            pg_conn = get_pg_connection()
        with pg_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO telemetry (rack, temp_c, vpd_kpa, co2_ppm, water_ph, water_ec_ms) VALUES (%s, %s, %s, %s, %s, %s)",
                (data["rack"], m["temp_c"], m["vpd_kpa"], m["co2_ppm"], m["water_ph"], m["water_ec_ms"])
            )
            pg_conn.commit()
    except Exception:
        print("💾 [OFFLINE FAILOVER] Cloud/DB unreachable -> Buffering telemetry to local SQLite!")
        sqlite_conn.execute("INSERT INTO offline_telemetry (payload) VALUES (?)", (raw_payload,))
        sqlite_conn.commit()

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="edge_aiops_engine")
client.on_message = on_message
client.connect(MQTT_BROKER, 1883, 60)
client.subscribe(SUB_TOPIC)

print("🧠 Edge AIOps Intelligence & Self-Healing Engine Active...")
client.loop_forever()