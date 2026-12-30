"""Experimento de inanición en el anillo de token.

Se modificó el tiempo de espera del nodo 0 para que pida la sección crítica
constantemente, y se mide cuánto esperan los otros nodos.

    python3 experimento_inanicion.py            el nodo 0 respeta el turno
    python3 experimento_inanicion.py --retener  el nodo 0 retiene el token un tiempo
"""
import argparse
import random
import time
from multiprocessing import Process, Queue

import algoritmos_exclusion as ape
from algoritmos_exclusion import configurar, execute_critical_section, log


def nodo_experimental(node_id, queues, num_nodes, vueltas, resultados, retener):
    entradas = 0
    espera_maxima = 0.0
    for vuelta in range(vueltas):
        # El nodo 0 pide la SC sin descansar; los demás hacen una pausa antes.
        if node_id != 0:
            time.sleep(random.uniform(0.2, 0.5) * ape.ESCALA)
        log(f"[Experimento] Nodo {node_id} solicita SC (vuelta {vuelta + 1})")
        solicitado = time.monotonic()
        queues[node_id].get()  # Espera el token
        espera_maxima = max(espera_maxima, time.monotonic() - solicitado)
        execute_critical_section(node_id, "Experimento")
        entradas += 1

        if retener and node_id == 0 and vuelta == 0:
            log("[Experimento] Nodo 0 retiene el token sin necesitarlo")
            time.sleep(4 * ape.ESCALA)
        next_node = (node_id + 1) % num_nodes
        log(f"[Experimento] Nodo {node_id} pasa Token a Nodo {next_node}")
        queues[next_node].put("TOKEN")
    resultados.put((node_id, entradas, espera_maxima))


def main():
    parser = argparse.ArgumentParser(description="Experimento de inanición")
    parser.add_argument("--retener", action="store_true", help="el nodo 0 retiene el token un tiempo")
    parser.add_argument("--rapido", action="store_true", help="reduce los tiempos de espera")
    args = parser.parse_args()
    configurar(args.rapido)

    num_nodes, vueltas = 3, 3
    queues = [Queue() for _ in range(num_nodes)]
    resultados = Queue()
    queues[0].put("TOKEN")
    nodes = [Process(target=nodo_experimental,
                     args=(i, queues, num_nodes, vueltas, resultados, args.retener))
             for i in range(num_nodes)]
    for n in nodes:
        n.start()
    valores = sorted(resultados.get() for _ in nodes)
    for n in nodes:
        n.join()

    log("\nNodo | Entradas a la SC | Espera máxima (s)")
    for node_id, entradas, espera in valores:
        log(f"{node_id:4} | {entradas:16} | {espera:17.2f}")
    if all(entradas == vueltas for _, entradas, _ in valores):
        log("Todos los nodos entraron a la SC: no hubo inanición.")


if __name__ == "__main__":
    main()
