"""Hace de switch: pone la demora del cable de cada PC con el comando tc de Linux.

Dentro de una sola computadora los mensajes llegan casi al instante. Con estas demoras
la red se parece a una real y se pueden ver diferencias entre las PC.
"""
import subprocess
import sys

from comun import NODOS

# Milisegundos que tarda un mensaje en un sentido entre PC1 y cada PC
DEMORAS = {"PC2": 2, "PC3": 10, "PC4": 20, "PC5": 40}


def tc(*argumentos, revisar=True):
    subprocess.run(["tc", *map(str, argumentos)], check=revisar, stderr=None if revisar else subprocess.DEVNULL)


def cables():
    """Busca el extremo de cada cable que está del lado del switch."""
    lineas = subprocess.run(["ip", "-o", "link"], capture_output=True, text=True, check=True).stdout.splitlines()
    nombres = {linea.split(": ")[0]: linea.split(": ")[1].split("@")[0] for linea in lineas}
    return {nodo: nombres[open(f"/enlaces/{nodo}").read().strip()] for nodo in NODOS}


def demora(ms, variable):
    return ["netem", "delay", f"{ms}ms"] + ([f"{ms / 4}ms", "distribution", "normal"] if variable else [])


def configurar(variable):
    cable = cables()
    for nodo in NODOS:
        tc("qdisc", "del", "dev", cable[nodo], "root", revisar=False)
    # Lo que va hacia PC2, PC3, PC4 y PC5
    for nodo, ms in DEMORAS.items():
        tc("qdisc", "add", "dev", cable[nodo], "root", "handle", "1:", *demora(ms, variable))
    # Lo que va hacia PC1: la demora depende de quién envía, para que la ida y la vuelta sean iguales
    pc1 = cable["PC1"]
    tc("qdisc", "add", "dev", pc1, "root", "handle", "1:", "prio", "bands", 5, "priomap", *[0] * 16)
    for banda, (nodo, ms) in enumerate(DEMORAS.items(), 2):
        tc("qdisc", "add", "dev", pc1, "parent", f"1:{banda}", "handle", f"1{banda}:", *demora(ms, variable))
        tc("filter", "add", "dev", pc1, "parent", "1:", "protocol", "ip", "u32",
           "match", "ip", "src", NODOS[nodo], "flowid", f"1:{banda}")


def cambiar_vuelta_pc5(ms, variable):
    """Cambia solo la demora de la vuelta hacia PC5, sin perder los mensajes que están viajando."""
    tc("qdisc", "change", "dev", cables()["PC5"], "root", "handle", "1:", *demora(ms, variable))


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "fija"
    if modo == "pico":
        cambiar_vuelta_pc5(200, False)
        print("Empieza el pico: la vuelta hacia PC5 tarda 200 ms")
    elif modo == "fin_pico":
        cambiar_vuelta_pc5(DEMORAS["PC5"], True)
        print(f"Termina el pico: la vuelta hacia PC5 tarda otra vez {DEMORAS['PC5']} ms")
    else:
        configurar(modo == "variable")
        print(f"Demora {modo} de ida hacia PC1: " + ", ".join(f"{n} {ms} ms" for n, ms in DEMORAS.items()))
