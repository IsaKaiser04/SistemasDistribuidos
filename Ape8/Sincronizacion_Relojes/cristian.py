"""Fase 2. Algoritmo de Cristian: PC1 da la hora y las demás corrigen su reloj."""
import argparse
import socket
import statistics
import threading
import time

from comun import NODOS, PUERTOS, YO, Reloj, codificar, decodificar, esperar_hasta, hora, registrar

PUERTO = PUERTOS["cristian"]
SERVIDOR = (NODOS["PC1"], PUERTO)
# Segundos de error que tiene cada PC al empezar. PC1 tiene la hora correcta.
DESFASES = {"PC2": -300, "PC3": 180, "PC4": -60, "PC5": 420}


def respuesta(reloj):
    return codificar(tipo="HORA", t2=reloj.ahora())


def servir_udp(reloj):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("", PUERTO))
        while True:
            _, cliente = s.recvfrom(1024)
            s.sendto(respuesta(reloj), cliente)


def servir_tcp(reloj):
    with socket.create_server(("", PUERTO)) as s:
        while True:
            conexion, _ = s.accept()
            with conexion:
                if conexion.recv(1024):
                    conexion.sendall(respuesta(reloj))


def servidor(segundos):
    reloj = Reloj()
    for servir in (servir_udp, servir_tcp):
        threading.Thread(target=servir, args=(reloj,), daemon=True).start()
    registrar(f"Servidor de tiempo listo en el puerto {PUERTO} (UDP y TCP)")
    time.sleep(segundos)


def pedir_hora(reloj, protocolo):
    """Pide la hora a PC1. Devuelve t1, t2 y t3."""
    tipo = socket.SOCK_DGRAM if protocolo == "udp" else socket.SOCK_STREAM
    with socket.socket(socket.AF_INET, tipo) as s:
        s.settimeout(2)
        s.connect(SERVIDOR)  # en TCP la conexión se abre antes de tomar t1
        t1 = reloj.ahora()
        s.send(codificar(tipo="SOLICITUD", de=YO))
        datos = decodificar(s.recv(1024))
        t3 = reloj.ahora()
    return t1, datos["t2"], t3


def cliente(protocolo, rondas, pausa, resumen):
    reloj = Reloj(DESFASES[YO])
    lineas = [f"{YO}: su reloj empieza con {reloj.desfase:+.0f} s de diferencia con PC1",
              " #  t1            t2            t3            RTT(ms)  Delay(ms)  Nuevo_Tiempo  Ajuste(s)    Dif.PC1(ms)"]
    lista_rtt, diferencias = [], []
    for ronda in range(1, rondas + 1):
        try:
            t1, t2, t3 = pedir_hora(reloj, protocolo)
        except socket.timeout:
            lineas.append(f"{ronda:2d}  PC1 no respondió a tiempo")
            continue
        rtt = t3 - t1
        delay = rtt / 2
        nuevo_tiempo = t2 + delay
        ajuste = nuevo_tiempo - t3
        reloj.ajustar(ajuste)
        # PC1 tiene desfase 0, así que el desfase que queda aquí es la diferencia real con PC1
        diferencia = reloj.desfase * 1000
        lista_rtt.append(rtt * 1000)
        diferencias.append(abs(diferencia))
        lineas.append(f"{ronda:2d}  {hora(t1)}  {hora(t2)}  {hora(t3)}  {rtt * 1000:7.3f}  {delay * 1000:9.3f}  "
                      f"{hora(nuevo_tiempo)}  {ajuste:+11.6f}  {diferencia:+11.3f}")
        time.sleep(pausa)
    if resumen:
        # De tantas rondas se muestran las 3 primeras y las que tardaron más del doble de lo normal
        limite = 2 * statistics.median(lista_rtt)
        elegidas = [linea for i, (linea, rtt) in enumerate(zip(lineas[2:], lista_rtt)) if i < 3 or rtt > limite]
        lineas = lineas[:2] + elegidas[:3] + ["..."] + elegidas[3:] + ["..."]
        lineas.append(f"{protocolo.upper()}, {len(lista_rtt)} rondas: RTT mínimo {min(lista_rtt):.3f}, "
                      f"mediano {statistics.median(lista_rtt):.3f} y máximo {max(lista_rtt):.3f} ms. "
                      f"Mayor diferencia con PC1: {max(diferencias):.3f} ms")
    # Se escribe todo junto al final para que no se mezcle con lo de las otras PC
    print("\n".join(lineas) + "\n", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--inicio", type=float, default=0, help="hora de la computadora en la que empiezan todas")
    p.add_argument("--protocolo", choices=["udp", "tcp"], default="udp")
    p.add_argument("--rondas", type=int, default=3)
    p.add_argument("--pausa", type=float, default=0.5)
    p.add_argument("--segundos", type=float, default=10, help="tiempo que atiende el servidor")
    p.add_argument("--resumen", action="store_true", help="muestra solo algunas rondas y el RTT mínimo, mediano y máximo")
    a = p.parse_args()
    if YO == "PC1":
        servidor(a.segundos)
    else:
        esperar_hasta(a.inicio)
        cliente(a.protocolo, a.rondas, a.pausa, a.resumen)
