"""Punto de entrada: productor -> cola -> procesador -> cola -> gateway -> workers (TCP).

    python main.py --locales                        levanta tambien los workers en esta PC
    python main.py --locales --estrategia cercania  regla fija, sin IA
    python main.py                                  workers ya iniciados en otras PC (config.json)
"""
import argparse
import json
import os
import socket
import subprocess
import sys
import time
from collections import Counter
from multiprocessing import Process, Queue
from pathlib import Path

from agente_ia import ESTRATEGIAS
from gateway import Gateway
from procesador import procesar_pedidos
from productor import FIN, generar_pedidos
from red import pedir

AQUI = Path(__file__).resolve().parent


def puerto_ocupado(puerto):
    with socket.socket() as s:
        # Linux retiene el puerto cerca de un minuto despues de cerrarlo; esto permite reutilizarlo.
        # En Windows no hace falta y esta opcion ocultaria un puerto que si esta en uso.
        if os.name != "nt":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", puerto))
            return False
        except OSError:
            return True


def levantar_workers(workers, silencio=False):
    for id_, w in workers.items():
        if puerto_ocupado(w["puerto"]):
            raise SystemExit(f"El puerto {w['puerto']} de {id_} ya esta en uso: cierra el otro worker primero.")
    salida = subprocess.DEVNULL if silencio else None
    procesos = {id_: subprocess.Popen([sys.executable, str(AQUI / "worker.py"), "--id", id_,
                                       "--puerto", str(w["puerto"])], stdout=salida)
                for id_, w in workers.items()}
    limite = time.monotonic() + 15
    for id_, w in workers.items():
        while True:
            if procesos[id_].poll() is not None:
                detener(procesos)
                raise SystemExit(f"{id_} no pudo iniciar: ¿esta ocupado el puerto {w['puerto']}?")
            try:
                pedir("127.0.0.1", w["puerto"], {"tipo": "ESTADO"}, timeout=1)
                break
            except OSError:
                if time.monotonic() > limite:
                    detener(procesos)
                    raise SystemExit(f"{id_} no responde en el puerto {w['puerto']}")
                time.sleep(0.1)
    return procesos


def detener(procesos):
    for p in procesos.values():
        p.terminate()
    for p in procesos.values():
        p.wait()


def ejecutar(workers, estrategia, pedidos, intervalo, semilla, al_asignar=None):
    """Ejecuta el flujo completo y devuelve las metricas."""
    generados, listos = Queue(), Queue()
    procesos = [Process(target=generar_pedidos, args=(generados, pedidos, intervalo, semilla)),
                Process(target=procesar_pedidos, args=(generados, listos))]
    for p in procesos:
        p.start()
    gateway = Gateway(workers, estrategia)
    n = 0
    while (pedido := listos.get()) is not FIN:
        gateway.asignar(pedido)
        n += 1
        if al_asignar:
            al_asignar(n)
    for p in procesos:
        p.join()
    tiempos = gateway.esperar_fin()
    a = gateway.asignaciones
    return {
        "estrategia": estrategia,
        "pedidos": pedidos,
        "asignados": len(a),
        "terminados": len(tiempos),
        "respuesta_media_s": sum(tiempos.values()) / len(tiempos) if tiempos else None,
        "respuesta_max_s": max(tiempos.values(), default=None),
        "decision_media_ms": 1000 * sum(x["decision_s"] for x in a) / len(a) if a else None,
        "distribucion": dict(sorted(Counter(x["worker"] for x in a).items())),
        "decisiones_respaldo": sum(x["respaldo"] for x in a),
    }


def main():
    p = argparse.ArgumentParser(description="Asignacion distribuida de pedidos")
    p.add_argument("--estrategia", choices=ESTRATEGIAS, default="ia")
    p.add_argument("--pedidos", type=int, default=8)
    p.add_argument("--intervalo", type=float, default=0.3, help="segundos entre pedidos")
    p.add_argument("--semilla", type=int, default=4)
    p.add_argument("--locales", action="store_true", help="levanta los workers en esta PC")
    args = p.parse_args()

    workers = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))["workers"]
    procesos = levantar_workers(workers) if args.locales else {}
    try:
        r = ejecutar(workers, args.estrategia, args.pedidos, args.intervalo, args.semilla)
    finally:
        detener(procesos)
    print("\n===== RESUMEN =====")
    for clave, valor in r.items():
        print(f"{clave:20} {valor:.2f}" if isinstance(valor, float) else f"{clave:20} {valor}")
    if r["decisiones_respaldo"]:
        print("AVISO: la IA no respondio en todas las decisiones; se uso la regla de respaldo.")


if __name__ == "__main__":
    main()
