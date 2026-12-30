"""Fase 4. Relojes lógicos de Lamport: un chat donde cada mensaje lleva un contador."""
import argparse
import random
import socket
import threading
import time

from comun import (NODOS, PUERTOS, YO, codificar, decodificar, esperar_hasta, guardar_eventos,
                   leer_eventos, registrar)

PUERTO = PUERTOS["lamport"]
TEXTOS = ["Hola", "Ya voy", "Revisa el informe", "Listo", "Nos vemos en clase", "Falta una captura", "De acuerdo"]


class Chat:
    def __init__(self):
        self.contador = 0
        self.eventos = []
        self.candado = threading.Lock()  # el envío y la recepción usan el mismo contador
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(("", PUERTO))

    def enviar(self, numero, destino):
        texto = random.choice(TEXTOS)
        mensaje = f"{YO}-{numero}"
        with self.candado:
            self.contador += 1
            self.socket.sendto(codificar(id=mensaje, de=YO, L=self.contador, texto=texto), (NODOS[destino], PUERTO))
            self.anotar("envía", mensaje)
            registrar(f"L={self.contador:2d}  envía  {mensaje} a {destino}: ({self.contador}, \"{texto}\")")

    def recibir(self):
        while True:
            datos = decodificar(self.socket.recv(1024))
            with self.candado:
                antes = self.contador
                self.contador = max(antes, datos["L"]) + 1
                self.anotar("recibe", datos["id"])
                registrar(f"L={self.contador:2d}  recibe {datos['id']} de {datos['de']}: "
                          f"max({antes}, {datos['L']}) + 1 = {self.contador}")

    def anotar(self, accion, mensaje):
        self.eventos.append({"nodo": YO, "L": self.contador, "accion": accion, "mensaje": mensaje})


def participar(inicio):
    chat = Chat()
    threading.Thread(target=chat.recibir, daemon=True).start()
    esperar_hasta(inicio)
    destinos = random.sample([n for n in NODOS if n != YO], 3)  # tres destinos distintos
    for numero, destino in enumerate(destinos, 1):
        time.sleep(random.uniform(0.1, 0.6))
        chat.enviar(numero, destino)
    esperar_hasta(inicio + 3)  # tiempo para que lleguen los últimos mensajes
    guardar_eventos("lamport", chat.eventos)


def analizar():
    """Revisa la causalidad: si A pasó antes que B, el contador de A debe ser menor."""
    eventos = leer_eventos("lamport")
    envios = {e["mensaje"]: e for e in eventos if e["accion"] == "envía"}
    recepciones = {e["mensaje"]: e for e in eventos if e["accion"] == "recibe"}
    print("\nOrden total de los eventos (por contador y, si hay empate, por número de PC). Se lee hacia abajo:")
    orden = [f"L={e['L']:2d}  {e['nodo']} {e['accion']:6s} {e['mensaje']}"
             for e in sorted(eventos, key=lambda e: (e["L"], e["nodo"]))]
    filas = -(-len(orden) // 3)  # se muestra en tres columnas
    for i in range(filas):
        print("  " + "    |  ".join(orden[i::filas]))
    bien = sum(envios[m]["L"] < r["L"] for m, r in recepciones.items())
    print(f"\nMensajes enviados: {len(envios)}. Recibidos: {len(recepciones)}.")
    print(f"Envío con contador menor que su recepción: {bien} de {len(recepciones)}.")
    en_orden = all(a["L"] < b["L"] for a, b in zip(eventos, eventos[1:]) if a["nodo"] == b["nodo"])
    print(f"El contador siempre aumenta dentro de cada PC: {'sí' if en_orden else 'no'}.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--inicio", type=float, default=0)
    p.add_argument("--analizar", action="store_true")
    a = p.parse_args()
    analizar() if a.analizar else participar(a.inicio)
