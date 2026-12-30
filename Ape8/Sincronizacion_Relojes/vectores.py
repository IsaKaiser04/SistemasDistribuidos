"""Fase 5. Vectores de tiempo: permiten saber si dos eventos son concurrentes."""
import argparse
import socket
import time

from comun import (NODOS, PUERTOS, YO, codificar, decodificar, esperar_hasta, guardar_eventos,
                   leer_eventos, registrar)

PUERTO = PUERTOS["vectores"]
POSICION = list(NODOS).index(YO)


class Nodo:
    def __init__(self):
        self.vector = [0] * len(NODOS)
        self.eventos = []
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(("", PUERTO))
        self.socket.settimeout(10)

    def anotar(self, nombre):
        self.eventos.append({"evento": nombre, "nodo": YO, "vector": list(self.vector)})
        registrar(f"{self.vector}  {nombre}")

    def evento_local(self, nombre):
        self.vector[POSICION] += 1
        self.anotar(f"evento local {nombre}")

    def enviar(self, mensaje, destino):
        self.vector[POSICION] += 1
        self.socket.sendto(codificar(id=mensaje, de=YO, V=self.vector), (NODOS[destino], PUERTO))
        self.anotar(f"envía {mensaje} a {destino}")

    def recibir(self):
        datos = decodificar(self.socket.recv(1024))
        self.vector = [max(w, v) for w, v in zip(self.vector, datos["V"])]
        self.vector[POSICION] += 1
        self.anotar(f"recibe {datos['id']} con V={datos['V']}")


def comparar(v, w):
    """v pasó antes que w si ninguna de sus posiciones es mayor y al menos una es menor."""
    if v == w:
        return "son el mismo evento"
    if all(a <= b for a, b in zip(v, w)):
        return "el primero pasó antes"
    if all(a >= b for a, b in zip(v, w)):
        return "el segundo pasó antes"
    return "son CONCURRENTES"


def participar(inicio):
    nodo = Nodo()
    esperar_hasta(inicio)
    if YO == "PC2":
        nodo.evento_local("a")
        nodo.enviar("m1", "PC3")
    elif YO == "PC1":
        time.sleep(0.005)  # m1 todavía está viajando: tarda 10 ms en llegar a PC3
        nodo.enviar("m2", "PC3")
    elif YO == "PC3":
        nodo.recibir()
        nodo.recibir()
        nodo.enviar("m3", "PC4")
    elif YO == "PC4":
        nodo.recibir()
    elif YO == "PC5":
        nodo.evento_local("b")
    guardar_eventos("vectores", nodo.eventos)


def analizar():
    eventos = leer_eventos("vectores")
    elegidos = [e for e in eventos if e["evento"].startswith(("envía", "evento local b"))]
    elegidos.sort(key=lambda e: e["evento"])
    print("\nComparación de los vectores:")
    for i, a in enumerate(elegidos):
        for b in elegidos[i + 1:]:
            print(f"  {a['nodo']} {a['evento']} {a['vector']}  y  {b['nodo']} {b['evento']} {b['vector']}: "
                  f"{comparar(a['vector'], b['vector'])}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--inicio", type=float, default=0)
    p.add_argument("--analizar", action="store_true")
    a = p.parse_args()
    analizar() if a.analizar else participar(a.inicio)
