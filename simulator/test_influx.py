from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from datetime import datetime, timezone

URL = "http://localhost:8086"
ORG = "ProyectoIoT"
BUCKET = "agua"

TOKEN = __import__("os").getenv("INFLUXDB_TOKEN")

if not TOKEN:
    print("❌ No se encontró INFLUXDB_TOKEN")
    print("Configura primero el token en PowerShell.")
    raise SystemExit(1)

print("Conectando a InfluxDB...")

client = InfluxDBClient(
    url=URL,
    token=TOKEN,
    org=ORG
)

try:
    # Comprobar conexión
    health = client.health()
    print(f"InfluxDB: {health.status}")

    # Crear una medición de prueba
    point = (
        Point("ph_suelo")
        .tag("device_id", "SENSOR_PH_001")
        .tag("point_id", "PUNTO_1")
        .field("value", 6.78)
        .time(datetime.now(timezone.utc))
    )

    write_api = client.write_api(write_options=SYNCHRONOUS)
    write_api.write(
        bucket=BUCKET,
        org=ORG,
        record=point
    )

    print("✅ Dato escrito correctamente en InfluxDB")

finally:
    client.close()
    print("Conexión cerrada.")