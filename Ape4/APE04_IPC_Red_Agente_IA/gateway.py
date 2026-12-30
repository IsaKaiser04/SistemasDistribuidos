"""Gateway: consulta el estado de los workers, pide una decision y envia el pedido."""
import math
import time

from agente_ia import ESTRATEGIAS
from red import pedir


class Gateway:
    def __init__(self, workers, estrategia):
        self.workers = workers  # {id: {"host", "puerto", "posicion"}}
        self.decidir = ESTRATEGIAS[estrategia]
        self.asignaciones = []

    def consultar(self, id_):
        w = self.workers[id_]
        return pedir(w["host"], w["puerto"], {"tipo": "ESTADO"}, timeout=1)

    def disponibles(self, pedido):
        activos = []
        for id_, w in self.workers.items():
            try:
                carga = self.consultar(id_)["carga"]
            except (OSError, ValueError):
                print(f"[Gateway]    {id_} no responde, se excluye", flush=True)
                continue
            activos.append({"id": id_, "carga": carga,
                            "distancia": round(math.dist(w["posicion"], pedido["destino"]), 1)})
        return activos

    def asignar(self, pedido):
        candidatos = self.disponibles(pedido)
        while candidatos:
            inicio = time.perf_counter()
            id_, razon = self.decidir(pedido, candidatos)
            decision_s = time.perf_counter() - inicio
            elegido = next(w for w in candidatos if w["id"] == id_)
            destino = self.workers[id_]
            try:
                pedir(destino["host"], destino["puerto"],
                      {"tipo": "PEDIDO", "pedido": pedido | {"distancia": elegido["distancia"]}})
            except (OSError, ValueError):
                print(f"[Gateway]    {id_} cayo al enviar {pedido['id']}, se reasigna", flush=True)
                candidatos.remove(elegido)
                continue
            vista = " ".join(f"{w['id']}(carga={w['carga']}, {w['distancia']} km)" for w in candidatos)
            print(f"[Gateway]    {pedido['id']} -> {id_} | {vista} | {razon}", flush=True)
            self.asignaciones.append({"pedido": pedido["id"], "worker": id_, "decision_s": decision_s,
                                      "respaldo": razon.startswith("RESPALDO")})
            return id_
        print(f"[Gateway]    {pedido['id']} SIN ASIGNAR: no hay workers activos", flush=True)
        return None

    def esperar_fin(self, timeout=120):
        """Espera a que los workers vacien sus colas y devuelve los pedidos terminados."""
        ids = {a["pedido"] for a in self.asignaciones}
        limite = time.monotonic() + timeout
        while True:
            terminados = {}
            activos = 0
            for id_ in self.workers:
                try:
                    estado = self.consultar(id_)
                except (OSError, ValueError):
                    continue
                activos += estado["carga"]
                terminados |= {t["id"]: t["respuesta_s"] for t in estado["terminados"] if t["id"] in ids}
            if activos == 0 or time.monotonic() > limite:
                return terminados
            time.sleep(0.2)
