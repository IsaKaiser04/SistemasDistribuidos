"""APE 09: exclusión mutua con procesos locales y colas de mensajes."""
import argparse
import multiprocessing as mp
import random
import time
from collections import deque
from queue import Empty


def log(texto):
    print(texto, flush=True)


def acceso(nodo, algoritmo, escala):
    log(f"[{algoritmo}] NODO {nodo} ENTRANDO a la Sección Crítica")
    time.sleep(random.uniform(0.5, 1.5) * escala)
    log(f"[{algoritmo}] NODO {nodo} SALIENDO de la Sección Crítica")


# 1. Servidor centralizado: REQUEST -> GRANT -> RELEASE.
def centralized_server(entrada, permisos, total):
    pendientes = deque()
    ocupado = None
    liberaciones = 0
    while liberaciones < total:
        tipo, nodo = entrada.get()
        if tipo == "REQUEST":
            pendientes.append(nodo)
        elif tipo == "RELEASE" and nodo == ocupado:
            log(f"[Centralizado] Nodo {nodo} -> servidor: RELEASE")
            ocupado = None
            liberaciones += 1
        if ocupado is None and pendientes:
            ocupado = pendientes.popleft()
            log(f"[Centralizado] Servidor -> Nodo {ocupado}: GRANT")
            permisos[ocupado].put("GRANT")


def centralized_node(nodo, entrada, permiso, rondas, escala):
    for _ in range(rondas):
        time.sleep(random.uniform(1, 4) * escala)
        log(f"[Centralizado] Nodo {nodo} -> servidor: REQUEST")
        entrada.put(("REQUEST", nodo))
        if permiso.get() == "GRANT":
            acceso(nodo, "Centralizado", escala)
            entrada.put(("RELEASE", nodo))


def esperar(procesos, limite=120):
    """Evita que una prueba con fallos deje procesos bloqueados."""
    fin = time.monotonic() + limite
    try:
        for p in procesos:
            p.join(max(0, fin - time.monotonic()))
            if p.is_alive() or p.exitcode != 0:
                raise RuntimeError(f"Proceso {p.name}: bloqueo o error")
    finally:
        for p in procesos:
            if p.is_alive():
                p.terminate()
        for p in procesos:
            p.join()


def run_centralized(n=3, rondas=2, escala=1):
    entrada = mp.Queue()
    permisos = [mp.Queue() for _ in range(n)]
    procesos = [mp.Process(target=centralized_server,
                            args=(entrada, permisos, n * rondas))]
    procesos += [mp.Process(target=centralized_node,
                             args=(i, entrada, permisos[i], rondas, escala))
                 for i in range(n)]
    for p in procesos:
        p.start()
    esperar(procesos)


# 2. Ricart y Agrawala: cada nodo mantiene su propio reloj y estado.
def ricart_agrawala_node(nodo, colas, n, rondas, escala, terminados, detener):
    reloj = 0
    estado = "RELEASED"
    solicitud = None
    respuestas = set()
    diferidos = set()
    completadas = 0
    siguiente = time.monotonic() + random.uniform(1, 4) * escala
    salida = 0.0

    def enviar(tipo, destino):
        nonlocal reloj
        reloj += 1
        colas[destino].put((tipo, nodo, reloj, solicitud))
        log(f"[R&A] Nodo {nodo} -> Nodo {destino}: {tipo} (reloj={reloj})")

    while not detener.is_set():
        ahora = time.monotonic()
        if estado == "RELEASED" and completadas < rondas and ahora >= siguiente:
            estado = "WANTED"
            reloj += 1
            solicitud = reloj
            respuestas.clear()
            log(f"[R&A] Nodo {nodo} solicita SC (Tiempo lógico: {solicitud})")
            for destino in range(n):
                if destino != nodo:
                    enviar("REQUEST", destino)

        if estado == "WANTED" and len(respuestas) == n - 1:
            estado = "HELD"
            log(f"[R&A] NODO {nodo} ENTRANDO a la Sección Crítica")
            salida = time.monotonic() + random.uniform(0.5, 1.5) * escala

        if estado == "HELD" and time.monotonic() >= salida:
            log(f"[R&A] NODO {nodo} SALIENDO de la Sección Crítica")
            estado = "RELEASED"
            solicitud = None
            for destino in sorted(diferidos):
                enviar("REPLY", destino)
            diferidos.clear()
            completadas += 1
            siguiente = time.monotonic() + random.uniform(1, 4) * escala
            if completadas == rondas:
                terminados.put(nodo)

        # Atender mensajes también cuando no se está solicitando la SC.
        try:
            tipo, origen, marca, prioridad = colas[nodo].get(timeout=0.01)
        except Empty:
            continue
        reloj = max(reloj, marca) + 1
        if tipo == "REQUEST":
            tiene_prioridad = (estado == "WANTED" and
                               (solicitud, nodo) < (prioridad, origen))
            if estado == "HELD" or tiene_prioridad:
                diferidos.add(origen)
                log(f"[R&A] Nodo {nodo} difiere REPLY a Nodo {origen}")
            else:
                enviar("REPLY", origen)
        elif tipo == "REPLY" and estado == "WANTED":
            respuestas.add(origen)


def run_ricart(n=3, rondas=2, escala=1):
    colas = [mp.Queue() for _ in range(n)]
    terminados = mp.Queue()
    detener = mp.Event()
    procesos = [mp.Process(target=ricart_agrawala_node,
                           args=(i, colas, n, rondas, escala, terminados, detener))
                for i in range(n)]
    for p in procesos:
        p.start()
    try:
        completados = set()
        limite = time.monotonic() + 120
        while len(completados) < n:
            completados.add(terminados.get(timeout=max(0.1, limite-time.monotonic())))
    finally:
        detener.set()
        esperar(procesos, limite=5)


# 3. Anillo: un token único circula en orden creciente de ID.
def token_ring_node(nodo, colas, n, rondas, escala, inicial=False):
    tiene_token = inicial
    for _ in range(rondas):
        if not tiene_token:
            assert colas[nodo].get() == "TOKEN"
        log(f"[Anillo] Nodo {nodo} tiene TOKEN")
        if random.choice([True, True, False]):
            acceso(nodo, "Anillo", escala)
        destino = (nodo + 1) % n
        log(f"[Anillo] Nodo {nodo} pasa Token a Nodo {destino}")
        colas[destino].put("TOKEN")
        tiene_token = False
        time.sleep(random.uniform(0.5, 1.5) * escala)


def run_token_ring(n=3, rondas=2, escala=1):
    colas = [mp.Queue() for _ in range(n)]
    procesos = [mp.Process(target=token_ring_node,
                           args=(i, colas, n, rondas, escala, i == 0))
                for i in range(n)]
    for p in procesos:
        p.start()
    esperar(procesos)


def main():
    parser = argparse.ArgumentParser(description="APE 09 - Exclusión mutua")
    parser.add_argument("opcion", nargs="?", choices=["1", "2", "3"])
    parser.add_argument("--rapido", action="store_true", help="Reduce tiempos de espera")
    args = parser.parse_args()
    print("--- Práctica de Exclusión Mutua Distribuida ---")
    print("1. Servidor Centralizado\n2. Ricart y Agrawala\n3. Anillo de Token")
    opcion = args.opcion or input("Seleccione el algoritmo a ejecutar (1-3): ")
    algoritmos = {"1": run_centralized, "2": run_ricart, "3": run_token_ring}
    if opcion not in algoritmos:
        print("Opción no válida.")
        return
    algoritmos[opcion](escala=0.05 if args.rapido else 1)
    print("Ejecución finalizada.")


if __name__ == "__main__":
    main()
