"""APE 9: tres algoritmos de exclusión mutua distribuida.

Usa los mismos nombres y mensajes que el código de la guía. Cada nodo es un
proceso y las colas (multiprocessing.Queue) hacen de canal de comunicación.

    python3 algoritmos_exclusion.py              muestra el menú
    python3 algoritmos_exclusion.py 2            ejecuta un algoritmo sin menú
    python3 algoritmos_exclusion.py 2 --detalle  muestra también los mensajes
    python3 algoritmos_exclusion.py 2 --rapido   reduce los tiempos de espera
"""
import argparse
import os
import random
import time
from multiprocessing import Event, Process, Queue
from queue import Empty

# Se leen del entorno para que también las reciban los procesos hijos en Windows.
ESCALA = float(os.environ.get("APE9_ESCALA", "1"))
DETALLE = os.environ.get("APE9_DETALLE") == "1"


def log(texto):
    print(texto, flush=True)


def mensaje(algo_name, texto):
    if DETALLE:
        log(f"[{algo_name}]    mensaje {texto}")


# ==========================================
# SECCIÓN CRÍTICA SIMULADA
# ==========================================
def execute_critical_section(node_id, algo_name):
    log(f"[{algo_name}] >> NODO {node_id} ENTRANDO a la Sección Crítica...")
    time.sleep(random.uniform(0.5, 1.5) * ESCALA)  # Simula trabajo en SC
    log(f"[{algo_name}] << NODO {node_id} SALIENDO de la Sección Crítica.")


# ==========================================
# 1. ALGORITMO SERVIDOR CENTRALIZADO
# ==========================================
def centralized_server(request_q, grant_queues, release_q):
    granted_to = None
    while True:
        # Revisar si alguien liberó
        if not release_q.empty():
            released_node = release_q.get()
            granted_to = None
            log(f"[Centralizado] Servidor: Nodo {released_node} liberó la SC.")

        # Si la SC está libre, otorgar al siguiente
        if granted_to is None and not request_q.empty():
            req_node = request_q.get()
            granted_to = req_node
            log(f"[Centralizado] Servidor: Otorgando SC a Nodo {req_node}")
            mensaje("Centralizado", f"GRANT: servidor -> nodo {req_node}")
            grant_queues[req_node].put("GRANT")
        time.sleep(0.05 * ESCALA)  # Pausa entre revisiones para no gastar CPU


def centralized_node(node_id, request_q, grant_q, release_q):
    for _ in range(2):  # Cada nodo entra 2 veces a la SC
        time.sleep(random.uniform(1, 4) * ESCALA)
        log(f"[Centralizado] Nodo {node_id} solicitando SC...")
        mensaje("Centralizado", f"REQUEST: nodo {node_id} -> servidor")
        request_q.put(node_id)

        msg = grant_q.get()  # Bloquea hasta recibir GRANT
        if msg == "GRANT":
            execute_critical_section(node_id, "Centralizado")
            mensaje("Centralizado", f"RELEASE: nodo {node_id} -> servidor")
            release_q.put(node_id)


def run_centralized(num_nodes=3):
    request_q = Queue()
    release_q = Queue()
    grant_queues = [Queue() for _ in range(num_nodes)]

    server = Process(target=centralized_server, args=(request_q, grant_queues, release_q))
    server.start()
    nodes = [Process(target=centralized_node, args=(i, request_q, grant_queues[i], release_q))
             for i in range(num_nodes)]
    for n in nodes:
        n.start()
    for n in nodes:
        n.join()

    time.sleep(1)  # Da tiempo a que el servidor registre la última liberación
    server.terminate()
    server.join()


# ==========================================
# 2. ALGORITMO RICART Y AGRAWALA
# ==========================================
def ricart_agrawala_node(node_id, queues, num_nodes, listos, fin):
    clock = 0
    state = "RELEASED"
    my_req_time = 0
    replies_received = 0
    deferred = []

    def enviar(tipo, destino, tiempo):
        mensaje("R&A", f"{tipo}: nodo {node_id} -> nodo {destino} (tiempo {tiempo})")
        queues[destino].put((tipo, node_id, tiempo))

    def atender(timeout=None):
        """Recibe un mensaje y lo responde o difiere. Sin timeout, espera bloqueado."""
        nonlocal clock, replies_received
        try:
            msg_type, src_id, req_time = queues[node_id].get(timeout=timeout)
        except Empty:
            return
        if msg_type == "REPLY":
            replies_received += 1
        elif msg_type == "REQUEST":
            clock = max(clock, req_time) + 1
            if state == "WANTED" and (my_req_time, node_id) < (req_time, src_id):
                # Tenemos prioridad, diferimos la respuesta
                mensaje("R&A", f"diferido: nodo {node_id} responderá después a nodo {src_id}")
                deferred.append(src_id)
            else:
                # El otro tiene prioridad, respondemos
                enviar("REPLY", src_id, clock)

    for _ in range(2):
        # Espera antes de solicitar. En el código de la guía el nodo no respondía
        # durante esta pausa ni al terminar, y los demás podían quedar bloqueados.
        limite = time.monotonic() + random.uniform(1, 4) * ESCALA
        while (restante := limite - time.monotonic()) > 0:
            atender(timeout=restante)

        # Solicitar SC
        state = "WANTED"
        clock += 1
        my_req_time = clock
        log(f"[R&A] Nodo {node_id} solicita SC (Tiempo lógico: {my_req_time})")
        for i in range(num_nodes):
            if i != node_id:
                enviar("REQUEST", i, my_req_time)

        # Esperar N-1 REPLY
        while replies_received < num_nodes - 1:
            atender()

        # Entrar a SC. Lo que llegue mientras tanto espera en la cola hasta salir.
        state = "HELD"
        execute_critical_section(node_id, "R&A")

        # Salir de SC
        state = "RELEASED"
        replies_received = 0
        for dest in deferred:
            enviar("REPLY", dest, clock)
        deferred.clear()

    # Seguir respondiendo hasta que todos los nodos terminen
    listos.put(node_id)
    while not fin.is_set():
        atender(timeout=0.05)


def run_ricart_agrawala(num_nodes=3):
    queues = [Queue() for _ in range(num_nodes)]
    listos = Queue()
    fin = Event()
    nodes = [Process(target=ricart_agrawala_node, args=(i, queues, num_nodes, listos, fin))
             for i in range(num_nodes)]
    for n in nodes:
        n.start()
    for _ in nodes:
        listos.get()
    fin.set()
    for n in nodes:
        n.join()


# ==========================================
# 3. ALGORITMO ANILLO DE TOKEN
# ==========================================
def token_ring_node(node_id, queues, num_nodes, initial_token=False):
    has_token = initial_token
    for _ in range(2):
        if not has_token:
            # Esperar Token
            msg = queues[node_id].get()
            if msg == "TOKEN":
                has_token = True

        # Decidir si queremos la SC
        want_cs = random.choice([True, True, False])  # Probabilidad alta de quererla
        if want_cs:
            execute_critical_section(node_id, "Anillo")

        # Pasar Token
        has_token = False
        next_node = (node_id + 1) % num_nodes
        log(f"[Anillo] Nodo {node_id} pasa Token a Nodo {next_node}")
        queues[next_node].put("TOKEN")

        time.sleep(random.uniform(0.5, 1.5) * ESCALA)  # Simula trabajo fuera de SC


def run_token_ring(num_nodes=3):
    queues = [Queue() for _ in range(num_nodes)]
    # El nodo 0 inicia con el token
    nodes = [Process(target=token_ring_node, args=(i, queues, num_nodes, i == 0))
             for i in range(num_nodes)]
    for n in nodes:
        n.start()
    for n in nodes:
        n.join()


# ==========================================
# MENÚ PRINCIPAL
# ==========================================
def configurar(rapido, detalle=False):
    global ESCALA, DETALLE
    ESCALA = 0.05 if rapido else 1
    DETALLE = detalle
    os.environ["APE9_ESCALA"] = str(ESCALA)
    os.environ["APE9_DETALLE"] = "1" if detalle else "0"


def main():
    parser = argparse.ArgumentParser(description="APE 9: exclusión mutua distribuida")
    parser.add_argument("opcion", nargs="?", choices=["1", "2", "3"])
    parser.add_argument("--detalle", action="store_true", help="muestra los mensajes entre nodos")
    parser.add_argument("--rapido", action="store_true", help="reduce los tiempos de espera")
    args = parser.parse_args()
    configurar(args.rapido, args.detalle)

    log("--- Práctica de Exclusión Mutua Distribuida ---")
    log("1. Servidor Centralizado")
    log("2. Ricart y Agrawala")
    log("3. Anillo de Token")
    choice = args.opcion or input("Seleccione el algoritmo a ejecutar (1-3): ")

    if choice == "1":
        run_centralized()
    elif choice == "2":
        run_ricart_agrawala()
    elif choice == "3":
        run_token_ring()
    else:
        log("Opción no válida.")


if __name__ == "__main__":
    main()
