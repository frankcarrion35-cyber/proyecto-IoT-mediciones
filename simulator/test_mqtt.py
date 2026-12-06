import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883
TOPIC = "prueba/python"


def on_connect(client, userdata, flags, reason_code, properties):
    print("========================================")
    print("CONEXIÓN MQTT")
    print("Código:", reason_code)
    print("========================================")

    if reason_code == 0:
        print("Conectado correctamente.")

        mensaje = "HOLA DESDE PYTHON"

        print("Publicando:", mensaje)

        resultado = client.publish(
            TOPIC,
            mensaje,
            qos=1
        )

        print("Código publish:", resultado.rc)

    else:
        print("ERROR DE CONEXIÓN")


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print("========================================")
    print("DESCONECTADO")
    print("Código:", reason_code)
    print("========================================")


print("Iniciando cliente Python MQTT...")

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="PYTHON_TEST_001",
    protocol=mqtt.MQTTv311
)

client.on_connect = on_connect
client.on_disconnect = on_disconnect

print("Broker:", BROKER)
print("Puerto:", PORT)
print("Topic:", TOPIC)

print("Conectando...")

client.connect(
    BROKER,
    PORT,
    keepalive=60
)

print("Iniciando loop MQTT...")

client.loop_forever()