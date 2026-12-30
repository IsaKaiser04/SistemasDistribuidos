"""Fase 3. Algoritmo de Berkeley: PC1 calcula el promedio de los cinco relojes y reparte el ajuste."""
import argparse
import socket
import time

from comun import NODOS, PUERTOS, YO, Reloj, codificar, decodificar, esperar_hasta, hora, registrar

PUERTO = PUERTOS["berkeley"]
# Hora que marca cada PC al empezar. Ninguna es la correcta.
HORAS = {"PC1": "10:00:00", "PC2": "10:05:00", "PC3": "09:55:00", "PC4": "10:12:00", "PC5": "09:50:00"}


def poner_hora(inicio):
    """Prepara el reloj para que marque la hora de HORAS en el instante de inicio."""
    h, m, s = map(int, HORAS[YO].split(":"))
    medianoche = inicio - inicio % 86400
    return Reloj(medianoche + h * 3600 + m * 60 + s - inicio)


def pedir_relojes(s, reloj):
    """Pide la hora a los esclavos. Devuelve cuánto se diferencia cada reloj del de PC1."""
    enviado, diferencias = {}, {YO: 0.0}
    for nodo, ip in NODOS.items():
        if nodo != YO:
            enviado[nodo] = reloj.ahora()
            s.sendto(codificar(tipo="PEDIR_HORA"), (ip, PUERTO))
    while len(diferencias) < len(NODOS):
        datos = decodificar(s.recv(1024))
        recibido = reloj.ahora()
        nodo = datos["de"]
        rtt = recibido - enviado[nodo]
        # La hora llegó con retraso: se le suma medio RTT antes de compararla
        diferencias[nodo] = datos["hora"] + rtt / 2 - recibido
        registrar(f"{nodo} respondió {hora(datos['hora'])}  RTT={rtt * 1000:.3f} ms  "
                  f"diferencia con PC1={diferencias[nodo]:+.6f} s")
    return diferencias


def coordinador(reloj):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("", PUERTO))
        s.settimeout(3)
        registrar("Soy el coordinador. Pido la hora a las demás PC")
        diferencias = pedir_relojes(s, reloj)
        promedio = sum(diferencias.values()) / len(diferencias)
        registrar(f"Diferencia promedio de los {len(diferencias)} relojes: {promedio:+.6f} s. "
                  f"Hora promedio: {hora(reloj.ahora() + promedio)}")
        for nodo, ip in NODOS.items():
            ajuste = promedio - diferencias[nodo]
            registrar(f"{nodo}: ajusta tu reloj sumando {ajuste:+.6f} segundos")
            if nodo == YO:
                reloj.ajustar(ajuste)
            else:
                s.sendto(codificar(tipo="AJUSTE", sumar=ajuste), (ip, PUERTO))
        time.sleep(1)
        registrar("Verificación: pido la hora otra vez")
        diferencias = pedir_relojes(s, reloj)
        registrar(f"Mayor diferencia entre dos relojes: {(max(diferencias.values()) - min(diferencias.values())) * 1000:.3f} ms")


def esclavo(reloj):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("", PUERTO))
        s.settimeout(10)
        pedidos = 0
        while pedidos < 2:  # el segundo pedido es el de la verificación
            contenido, origen = s.recvfrom(1024)
            datos = decodificar(contenido)
            if datos["tipo"] == "PEDIR_HORA":
                s.sendto(codificar(tipo="MI_HORA", de=YO, hora=reloj.ahora()), origen)
                pedidos += 1
            elif datos["tipo"] == "AJUSTE":
                antes = hora(reloj.ahora())
                reloj.ajustar(datos["sumar"])
                registrar(f"Sumo {datos['sumar']:+.6f} s: mi reloj pasa de {antes} a {hora(reloj.ahora())}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--inicio", type=float, required=True)
    a = p.parse_args()
    mi_reloj = poner_hora(a.inicio)
    registrar(f"ANTES: mi reloj marca {hora(a.inicio + mi_reloj.desfase)}")
    if YO == "PC1":
        esperar_hasta(a.inicio)
        coordinador(mi_reloj)
    else:
        esclavo(mi_reloj)
    # Todas leen su reloj en el mismo instante, tres segundos después de empezar
    final = a.inicio + 3
    esperar_hasta(final)
    registrar(f"DESPUÉS: mi reloj marca {hora(final + mi_reloj.desfase)}")
