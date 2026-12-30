"""Mensajes por sockets TCP: un objeto JSON por linea.

TCP es un flujo de bytes, no conserva los limites de cada mensaje; el salto de
linea indica donde termina cada uno.
"""
import json
import socket


def enviar_json(sock, dato):
    sock.sendall(json.dumps(dato, ensure_ascii=False).encode("utf-8") + b"\n")


def recibir_json(sock):
    with sock.makefile("r", encoding="utf-8") as f:
        linea = f.readline()
    if not linea:
        raise ConnectionError("conexion cerrada sin datos")
    return json.loads(linea)


def pedir(host, puerto, dato, timeout=3.0):
    """Abre una conexion, envia una peticion y devuelve la respuesta."""
    with socket.create_connection((host, puerto), timeout=timeout) as s:
        enviar_json(s, dato)
        return recibir_json(s)
