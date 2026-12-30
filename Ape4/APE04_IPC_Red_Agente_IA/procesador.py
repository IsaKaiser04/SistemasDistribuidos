"""Proceso intermedio (IPC): valida los pedidos y los pasa a la cola del gateway."""
import time

from productor import FIN


def es_valido(pedido):
    return bool(pedido.get("id")) and len(pedido.get("destino", [])) == 2 and pedido.get("items", 0) > 0


def procesar_pedidos(cola_entrada, cola_salida):
    while (pedido := cola_entrada.get()) is not FIN:
        if not es_valido(pedido):
            print(f"[Procesador] descartado: {pedido}", flush=True)
            continue
        pedido["creado"] = time.time()
        # Tiempo de preparacion segun la cantidad de items (segundos simulados)
        pedido["preparacion"] = 0.2 + 0.1 * pedido["items"]
        cola_salida.put(pedido)
    cola_salida.put(FIN)
