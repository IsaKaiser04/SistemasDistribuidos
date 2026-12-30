"""Fase 3 y 4: compara estrategias con los mismos pedidos y distinta carga.

    python comparar.py            solo reglas fijas
    python comparar.py --ia       incluye la IA (necesita Ollama o IA_URL)
"""
import argparse
import csv
import json
from pathlib import Path

from main import AQUI, detener, ejecutar, levantar_workers

CARGAS = {"baja": 1.0, "alta": 0.1}  # segundos entre pedidos


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ia", action="store_true")
    p.add_argument("--pedidos", type=int, default=15)
    args = p.parse_args()
    workers = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))["workers"]
    filas = []
    for carga, intervalo in CARGAS.items():
        for estrategia in ["cercania", "costo"] + (["ia"] if args.ia else []):
            procesos = levantar_workers(workers, silencio=True)
            try:
                r = ejecutar(workers, estrategia, args.pedidos, intervalo, semilla=4)
            finally:
                detener(procesos)
            filas.append({"carga": carga} | r)
    destino = Path(AQUI / "resultados")
    destino.mkdir(exist_ok=True)
    nombre = "comparacion_con_ia.csv" if args.ia else "comparacion_reglas.csv"
    with open(destino / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=filas[0])
        w.writeheader()
        w.writerows({k: round(v, 3) if isinstance(v, float) else v for k, v in fila.items()} for fila in filas)
    print(f"\n{'carga':6} {'estrategia':10} {'media s':>8} {'max s':>7} {'decision ms':>12}  distribucion")
    for r in filas:
        print(f"{r['carga']:6} {r['estrategia']:10} {r['respuesta_media_s']:8.2f} {r['respuesta_max_s']:7.2f} "
              f"{r['decision_media_ms']:12.2f}  {r['distribucion']}"
              + (f"  (respaldo: {r['decisiones_respaldo']})" if r["decisiones_respaldo"] else ""))


if __name__ == "__main__":
    main()
