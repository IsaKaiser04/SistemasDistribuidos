"""Nodo trabajador: recibe pedidos por TCP y los atiende uno por uno.

    python worker.py --id W1 --puerto 7001
"""
import argparse
import os
import queue
import socketserver
import threading
import time

from red import enviar_json, recibir_json


class Worker:
    def __init__(self, id_):
        self.id = id_
        self.cola = queue.Queue()
        self.carga = 0  # pedidos en espera + en curso
        self.terminados = []
        self.candado = threading.Lock()
        threading.Thread(target=self.trabajar, daemon=True).start()

    def trabajar(self):
        while True:
            pedido = self.cola.get()
            print(f"[{self.id}] atiende {pedido['id']} ({pedido['distancia']:.1f} km)", flush=True)
            # Simulacion: preparacion + viaje (0,1 s por km)
            time.sleep(pedido["preparacion"] + 0.1 * pedido["distancia"])
            with self.candado:
                self.carga -= 1
                self.terminados.append({"id": pedido["id"], "respuesta_s": time.time() - pedido["creado"]})
            print(f"[{self.id}] termina {pedido['id']}", flush=True)

    def atender(self, peticion):
        tipo = peticion.get("tipo")
        if tipo == "PEDIDO":
            with self.candado:
                self.carga += 1
                carga = self.carga
            self.cola.put(peticion["pedido"])
            return {"estado": "ACEPTADO", "worker": self.id, "carga": carga}
        if tipo == "ESTADO":
            with self.candado:
                return {"worker": self.id, "carga": self.carga, "terminados": list(self.terminados)}
        return {"error": f"tipo desconocido: {tipo}"}


class Servidor(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # en Linux permite reiniciar sin esperar un minuto


def crear_servidor(id_, host, puerto):
    worker = Worker(id_)

    class Manejador(socketserver.BaseRequestHandler):
        def handle(self):
            try:
                enviar_json(self.request, worker.atender(recibir_json(self.request)))
            except (OSError, ValueError) as e:
                print(f"[{id_}] peticion invalida: {e}", flush=True)

    return Servidor((host, puerto), Manejador)


def main():
    p = argparse.ArgumentParser(description="Nodo trabajador")
    p.add_argument("--id", required=True)
    p.add_argument("--puerto", type=int, required=True)
    p.add_argument("--host", default="127.0.0.1", help="0.0.0.0 para aceptar conexiones de la LAN")
    args = p.parse_args()
    with crear_servidor(args.id, args.host, args.puerto) as servidor:
        print(f"[{args.id}] escuchando en {args.host}:{args.puerto}", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
