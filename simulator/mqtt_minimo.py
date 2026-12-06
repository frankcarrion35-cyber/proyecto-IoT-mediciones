import time
import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883

print("Iniciando prueba MQTT...")

client = mqtt.Client(
    client_id="PYTHON_MINIMO_001",
    protocol=mqtt.MQTTv311
)

print("Conectando...")

try:
    client.connect(BROKER, PORT, 60)
    print("connect() OK")

except Exception as e:
    print("ERROR:", repr(e))
    raise SystemExit

print("Iniciando loop...")
client.loop_start()

time.sleep(2)

print("¿Conectado?:", client.is_connected())

if client.is_connected():

    print("Publicando...")

    resultado = client.publish(
        "prueba/python",
        "HOLA DESDE PYTHON",
        qos=0
    )

    print("Resultado:", resultado.rc)

    time.sleep(2)

else:

    print("NO ESTÁ CONECTADO")

client.loop_stop()

try:
    client.disconnect()
except:
    pass

print("Fin de la prueba.")