"""Une las capturas de varias PC en un solo archivo .pcap, ordenado por hora."""
import struct
import sys


def leer(ruta):
    with open(ruta, "rb") as archivo:
        cabecera = archivo.read(24)
        paquetes = []
        while encabezado := archivo.read(16):
            segundos, micros, largo, _ = struct.unpack("<IIII", encabezado)
            paquetes.append(((segundos, micros), encabezado + archivo.read(largo)))
    return cabecera, paquetes


if __name__ == "__main__":
    salida, *entradas = sys.argv[1:]
    todos = []
    for entrada in entradas:
        cabecera, paquetes = leer(entrada)
        todos += paquetes
    todos.sort(key=lambda p: p[0])
    with open(salida, "wb") as archivo:
        archivo.write(cabecera)
        archivo.writelines(p[1] for p in todos)
    print(f"Captura guardada: {salida.split('/')[-1]} ({len(todos)} paquetes)")
