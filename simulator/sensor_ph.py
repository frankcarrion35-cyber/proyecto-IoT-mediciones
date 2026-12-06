import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt


# ==========================================
# CONFIGURACIÓN
# ==========================================

BROKER = "127.0.0.1"
PORT = 1883

TOPIC = "iot/suelo/punto1/ph"

DEVICE_ID = "SENSOR_PH_SUELO_001"
POINT_ID = "PUNTO_1"

INTERVALO = 15  # segundos


# ==========================================
# CONEXIÓN MQTT
# ==========================================

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="SIMULADOR_PH_SUELO_001",
    protocol=mqtt.MQTTv311
)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("MQTT: conexión establecida correctamente.")
    else:
        print(f"MQTT: error de conexión. Código: {reason_code}")


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"MQTT: conexión perdida. Código: {reason_code}")


client.on_connect = on_connect
client.on_disconnect = on_disconnect


# ==========================================
# CONECTAR
# ==========================================

print("Conectando al broker MQTT...")
print(f"Broker : {BROKER}:{PORT}")
print(f"Topic  : {TOPIC}")

client.connect(BROKER, PORT, keepalive=60)
client.loop_start()

time.sleep(2)


# ==========================================
# SENSOR VIRTUAL
# ==========================================

print("------------------------------------------")
print("SENSOR VIRTUAL DE pH DEL SUELO INICIADO")
print("------------------------------------------")


try:

    while True:

        # Valor simulado de pH del suelo
        valor_ph = round(random.uniform(5.8, 6.8), 2)

        timestamp = datetime.now(timezone.utc).isoformat()

        datos = {
            "device_id": DEVICE_ID,
            "point_id": POINT_ID,
            "sensor": "pH_suelo",
            "value": valor_ph,
            "unit": "pH",
            "timestamp": timestamp
        }

        resultado = client.publish(
            TOPIC,
            json.dumps(datos),
            qos=1
        )

        if resultado.rc == mqtt.MQTT_ERR_SUCCESS:
            print(
                f"[{timestamp}] "
                f"pH suelo = {valor_ph} "
                f"→ enviado correctamente"
            )
        else:
            print(
                f"❌ Error publicando MQTT. "
                f"Código: {resultado.rc}"
            )

        time.sleep(INTERVALO)


except KeyboardInterrupt:

    print("\nDeteniendo sensor virtual...")

finally:

    client.loop_stop()
    client.disconnect()

    print("Sensor virtual detenido.")