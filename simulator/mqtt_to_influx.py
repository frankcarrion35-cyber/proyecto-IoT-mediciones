import os
import json
from datetime import datetime

import paho.mqtt.client as mqtt
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS


# ==========================================
# CONFIGURACIÓN MQTT
# ==========================================

MQTT_BROKER = "127.0.0.1"
MQTT_PORT = 1883

MQTT_TOPIC = "iot/suelo/punto1/ph"


# ==========================================
# CONFIGURACIÓN INFLUXDB
# ==========================================

INFLUX_URL = "http://localhost:8086"
INFLUX_ORG = "ProyectoIoT"
INFLUX_BUCKET = "agua"

INFLUX_TOKEN = os.getenv("INFLUXDB_TOKEN")


# ==========================================
# COMPROBAR TOKEN
# ==========================================

if not INFLUX_TOKEN:
    print("❌ No se encontró INFLUXDB_TOKEN.")
    print("Configura el token en esta ventana de PowerShell.")
    raise SystemExit(1)


# ==========================================
# CONEXIÓN INFLUXDB
# ==========================================

influx_client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)

write_api = influx_client.write_api(
    write_options=SYNCHRONOUS
)


# ==========================================
# CONEXIÓN MQTT
# ==========================================

def on_connect(client, userdata, flags, reason_code, properties):

    print("=" * 55)
    print("MQTT CONECTADO")
    print(f"Broker : {MQTT_BROKER}:{MQTT_PORT}")
    print(f"Topic  : {MQTT_TOPIC}")
    print(f"Código : {reason_code}")
    print("=" * 55)

    result = client.subscribe(MQTT_TOPIC, qos=1)

    if result[0] == mqtt.MQTT_ERR_SUCCESS:
        print("✅ Suscrito al topic correctamente.")
        print("Esperando datos de pH del suelo...\n")
    else:
        print("❌ Error al suscribirse.")


# ==========================================
# RECEPCIÓN DE MENSAJES
# ==========================================

def on_message(client, userdata, message):

    try:

        texto = message.payload.decode("utf-8")

        print("-" * 55)
        print("MENSAJE MQTT RECIBIDO")
        print(texto)

        datos = json.loads(texto)

        # ----------------------------------
        # EXTRAER DATOS
        # ----------------------------------

        device_id = datos["device_id"]
        point_id = datos["point_id"]
        sensor = datos["sensor"]
        value = float(datos["value"])
        unit = datos["unit"]
        timestamp = datos["timestamp"]

        # ----------------------------------
        # VALIDAR PH
        # ----------------------------------

        if value < 0 or value > 14:

            print(
                f"⚠️ Valor de pH fuera del rango válido: {value}"
            )

            return

        # ----------------------------------
        # CONVERTIR FECHA
        # ----------------------------------

        fecha = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        # ----------------------------------
        # CREAR PUNTO INFLUXDB
        # ----------------------------------

        point = (
            Point("ph_suelo")
            .tag("device_id", device_id)
            .tag("point_id", point_id)
            .tag("sensor", sensor)
            .tag("unit", unit)
            .field("value", value)
            .time(fecha)
        )

        # ----------------------------------
        # GUARDAR
        # ----------------------------------

        write_api.write(
            bucket=INFLUX_BUCKET,
            org=INFLUX_ORG,
            record=point
        )

        print(
            f"✅ Guardado en InfluxDB | "
            f"pH suelo={value} | "
            f"Punto={point_id}"
        )

    except json.JSONDecodeError:

        print("❌ El mensaje MQTT no contiene un JSON válido.")

    except KeyError as error:

        print(f"❌ Falta el campo: {error}")

    except ValueError as error:

        print(f"❌ Error convirtiendo los datos: {error}")

    except Exception as error:

        print(f"❌ Error procesando mensaje: {error}")


# ==========================================
# CLIENTE MQTT
# ==========================================

mqtt_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="PROCESADOR_PH_SUELO_001",
    protocol=mqtt.MQTTv311
)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message


# ==========================================
# INICIAR
# ==========================================

try:

    print("Conectando al broker MQTT...")

    mqtt_client.connect(
        MQTT_BROKER,
        MQTT_PORT,
        keepalive=60
    )

    print("✅ Conexión MQTT iniciada.")
    print("Esperando mensajes...\n")

    mqtt_client.loop_forever()

except KeyboardInterrupt:

    print("\nProcesador detenido por el usuario.")

finally:

    influx_client.close()

    print("Conexión con InfluxDB cerrada.")