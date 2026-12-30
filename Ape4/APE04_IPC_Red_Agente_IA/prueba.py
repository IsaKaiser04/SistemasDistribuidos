"""Pruebas automaticas: flujo completo, caida de un worker y cliente de la IA.

El modelo se sustituye por un servidor HTTP de prueba con el formato de Ollama:
comprueba la integracion, NO la calidad de las decisiones de un modelo real.
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import agente_ia
from main import detener, ejecutar, levantar_workers

WORKERS = {id_: {"host": "127.0.0.1", "puerto": 7100 + i, "posicion": pos}
           for i, (id_, pos) in enumerate({"W1": [5, 5], "W2": [0, 0], "W3": [10, 10]}.items(), 1)}


class ModeloFalso(BaseHTTPRequestHandler):
    respuesta = '{"worker": "W2", "razon": "prueba"}'

    def do_POST(self):
        json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        cuerpo = json.dumps({"message": {"content": self.respuesta}}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, *a):
        pass


def main():
    print("1) Flujo completo con reglas")
    procesos = levantar_workers(WORKERS)
    try:
        r = ejecutar(WORKERS, "costo", 6, 0.1, 1)
        assert r["asignados"] == r["terminados"] == 6, r

        print("\n2) W1 cae despues del segundo pedido: los siguientes van a W2 y W3")
        vistos = []

        def tumbar(n):
            vistos.append(n)
            if n == 2:
                procesos["W1"].terminate()
                procesos["W1"].wait()
        r = ejecutar(WORKERS, "costo", 8, 0.3, 2, al_asignar=tumbar)
        assert len(vistos) == r["asignados"] == 8, r
    finally:
        detener(procesos)

    print("\n3) Cliente de la IA contra un servidor de prueba")
    servidor = HTTPServer(("127.0.0.1", 0), ModeloFalso)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    agente_ia.URL = f"http://127.0.0.1:{servidor.server_port}/api/chat"
    pedido = {"id": "P", "prioridad": "alta", "items": 1}
    nodos = [{"id": "W1", "carga": 0, "distancia": 1.0}, {"id": "W2", "carga": 9, "distancia": 9.0}]
    assert agente_ia.por_ia(pedido, nodos) == ("W2", "IA: prueba")
    ModeloFalso.respuesta = '{"worker": "W9"}'
    id_, razon = agente_ia.por_ia(pedido, nodos)
    assert id_ == "W1" and razon.startswith("RESPALDO")
    servidor.shutdown()
    servidor.server_close()
    id_, razon = agente_ia.por_ia(pedido, nodos)
    assert id_ == "W1"
    print("\nCORRECTO: las 3 pruebas pasaron.")


if __name__ == "__main__":
    main()
