"""Experimento: demanda continua del nodo 0 y circulación del token."""
import argparse
import multiprocessing as mp
import random
import time
from algoritmos_exclusion import acceso, esperar, log


def nodo_experimental(nodo, colas, n, vueltas, escala, resultados, retener):
    entradas = 0
    inicio = time.monotonic()
    espera_maxima = 0.0
    for vuelta in range(vueltas):
        # Todos solicitan la SC. El nodo 0 no descansa fuera de ella.
        if nodo != 0:
            time.sleep(random.uniform(0.2, 0.5) * escala)
        log(f"[Experimento] Nodo {nodo} solicita SC (vuelta {vuelta + 1})")
        solicitado = time.monotonic()
        assert colas[nodo].get() == "TOKEN"
        espera_maxima = max(espera_maxima, time.monotonic() - solicitado)
        acceso(nodo, "Experimento", escala)
        entradas += 1
        # Escenario opcional: retención indebida y finita del token.
        # Demuestra bloqueo temporal; no prueba inanición infinita.
        if retener and nodo == 0 and vuelta == 0:
            log("[Experimento] Nodo 0 retiene indebidamente el token")
            time.sleep(4 * escala)
        destino = (nodo + 1) % n
        log(f"[Experimento] Nodo {nodo} pasa TOKEN a Nodo {destino}")
        colas[destino].put("TOKEN")
    resultados.put((nodo, entradas, espera_maxima, time.monotonic() - inicio))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retener", action="store_true",
                        help="Simula retención temporal indebida del token")
    parser.add_argument("--rapido", action="store_true")
    args = parser.parse_args()
    n, vueltas = 3, 3
    escala = 0.05 if args.rapido else 1
    colas = [mp.Queue() for _ in range(n)]
    resultados = mp.Queue()
    colas[0].put("TOKEN")
    procesos = [mp.Process(target=nodo_experimental,
                           args=(i, colas, n, vueltas, escala, resultados, args.retener))
                for i in range(n)]
    for p in procesos:
        p.start()
    esperar(procesos)
    valores = sorted(resultados.get(timeout=2) for _ in range(n))
    print("\nNodo | Entradas SC | Espera máxima (s) | Duración local (s)")
    for nodo, entradas, espera, duracion in valores:
        print(f"{nodo:4} | {entradas:11} | {espera:17.3f} | {duracion:18.3f}")
    print("No hubo inanición observada: todos accedieron a la SC.")
    if args.retener:
        print("La retención finita incrementa la espera de los otros nodos.")
    print("Un token retenido indefinidamente impediría el progreso del anillo.")


if __name__ == "__main__":
    main()
