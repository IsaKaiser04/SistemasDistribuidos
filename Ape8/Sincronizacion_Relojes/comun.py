"""Lo que comparten los cuatro algoritmos: direcciones, reloj de cada PC y mensajes."""
import json
import os
import time

NODOS = {
    "PC1": "192.168.8.10",
    "PC2": "192.168.8.11",
    "PC3": "192.168.8.12",
    "PC4": "192.168.8.13",
    "PC5": "192.168.8.14",
}
PUERTOS = {"cristian": 8801, "berkeley": 8802, "lamport": 8803, "vectores": 8804}

YO = os.environ.get("NODO", "PC1")


class Reloj:
    """Reloj local de una PC.

    Los contenedores usan el reloj de la misma computadora y no lo pueden cambiar.
    Por eso cada PC guarda un desfase en segundos y lo suma a esa hora.
    """

    def __init__(self, desfase=0.0):
        self.desfase = desfase

    def ahora(self):
        return time.time() + self.desfase

    def ajustar(self, segundos):
        self.desfase += segundos


def hora(segundos):
    """Escribe una hora con milisegundos, por ejemplo 10:05:00.123 (UTC)."""
    milis = round(segundos * 1000)
    return time.strftime("%H:%M:%S", time.gmtime(milis // 1000)) + f".{milis % 1000:03d}"


def registrar(texto):
    print(f"[{YO}] {texto}", flush=True)


def codificar(**datos):
    """Los mensajes viajan como texto JSON para poder leerlos en Wireshark."""
    return json.dumps(datos).encode()


def decodificar(contenido):
    return json.loads(contenido.decode())


def esperar_hasta(instante):
    """Espera hasta una hora de la computadora, para que todas las PC empiecen juntas."""
    time.sleep(max(0, instante - time.time()))


def guardar_eventos(nombre, eventos):
    with open(f"/resultados/partes/{nombre}_{YO}.json", "w") as archivo:
        json.dump(eventos, archivo)


def leer_eventos(nombre):
    eventos = []
    for nodo in NODOS:
        with open(f"/resultados/partes/{nombre}_{nodo}.json") as archivo:
            eventos += json.load(archivo)
    return eventos
