import socket
import struct

HOST = "127.0.0.1"
PORT = 1883
CLIENT_ID = "PYTHON_RAW_001"


def encode_string(text):
    data = text.encode("utf-8")
    return struct.pack("!H", len(data)) + data


# Cabecera variable MQTT CONNECT
variable_header = (
    encode_string("MQTT")  # Protocol Name
    + bytes([4])            # MQTT 3.1.1
    + bytes([2])            # Clean Session
    + struct.pack("!H", 60) # Keep Alive = 60 s
)

# Payload
payload = encode_string(CLIENT_ID)

# Remaining Length
remaining_length = len(variable_header) + len(payload)

# Fixed header
packet = bytes([0x10, remaining_length]) + variable_header + payload

print("========================================")
print("PRUEBA MQTT DIRECTA POR SOCKET")
print("========================================")
print(f"Conectando a {HOST}:{PORT}...")
print(f"Paquete CONNECT: {packet.hex()}")

try:
    sock = socket.create_connection((HOST, PORT), timeout=5)

    print("TCP conectado correctamente.")
    print("Enviando paquete MQTT CONNECT...")

    sock.sendall(packet)

    print("Esperando respuesta CONNACK...")

    response = sock.recv(10)

    if response:
        print("RESPUESTA RECIBIDA:")
        print(response.hex())

        if response[0] == 0x20:
            print("✅ MOSQUITTO RESPONDIÓ CON CONNACK")

            if len(response) >= 4:
                return_code = response[3]

                if return_code == 0:
                    print("✅ CONEXIÓN MQTT ACEPTADA")
                else:
                    print(f"❌ MQTT RECHAZÓ LA CONEXIÓN. Código: {return_code}")
        else:
            print("⚠️ La respuesta no parece ser CONNACK.")
    else:
        print("❌ No se recibió ninguna respuesta.")

    sock.close()

except Exception as e:
    print(f"❌ ERROR: {e}")

print("========================================")
print("FIN")
print("========================================")