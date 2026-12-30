"""Proceso generador de pedidos (IPC): los coloca en una multiprocessing.Queue."""
import random
import time

FIN = None  # marca de fin de la cola


def generar_pedidos(cola, cantidad, intervalo, semilla):
    azar = random.Random(semilla)
    for i in range(1, cantidad + 1):
        pedido = {
            "id": f"PED-{i:03d}",
            "destino": [round(azar.uniform(0, 10), 1), round(azar.uniform(0, 10), 1)],  # km
            "prioridad": azar.choice(["alta", "media", "baja"]),
            "items": azar.randint(1, 5),
        }
        print(f"[Productor]  {pedido['id']} destino={pedido['destino']} prioridad={pedido['prioridad']}", flush=True)
        cola.put(pedido)
        time.sleep(intervalo)
    cola.put(FIN)
