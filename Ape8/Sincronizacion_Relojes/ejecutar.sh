#!/usr/bin/env bash
# Ejecuta las fases de la práctica y guarda el texto y la captura de cada una en resultados/
# Uso: ./ejecutar.sh [red|cristian|berkeley|lamport|vectores|latencia|todo]
set -euo pipefail
cd "$(dirname "$0")"

PCS="pc1 pc2 pc3 pc4 pc5"

en() { docker compose exec -T "$@"; }

# capturar PC NOMBRE PUERTO SEGUNDOS [opciones de tcpdump]
capturar() {
  local pc=$1 nombre=$2 puerto=$3 segundos=$4
  shift 4
  docker compose exec -d "$pc" timeout -s INT "$segundos" \
    tcpdump -Z root -i eth0 -U -w "/resultados/partes/${nombre}_$pc.pcap" "$@" port "$puerto"
}

unir() { # unir NOMBRE PC...
  local nombre=$1 partes="" pc
  shift
  for pc in "$@"; do partes+=" /resultados/partes/${nombre}_$pc.pcap"; done
  # shellcheck disable=SC2086
  en pc1 python unir_capturas.py "/resultados/$nombre.pcap" $partes
}

en_cinco_segundos() { echo $(($(date +%s) + 5)); }

red() {
  # Cada PC hace ping a las otras cuatro. Se muestra el segundo, porque el primero también busca la dirección MAC
  local origen destino tiempo bien=0
  for origen in 1 2 3 4 5; do
    for destino in 1 2 3 4 5; do
      [ "$origen" = "$destino" ] && continue
      tiempo=$(en "pc$origen" ping -c 2 -i 0.3 -W 2 "192.168.8.$((destino + 9))" | grep -oE 'icmp_seq=2 .*' | grep -oE 'time=.*' || true)
      echo "PC$origen (192.168.8.$((origen + 9))) -> PC$destino (192.168.8.$((destino + 9))): ${tiempo:-sin respuesta}"
      [ -n "$tiempo" ] && bien=$((bien + 1))
    done
  done
  echo "Pings respondidos: $bien de 20"
}

# Un ping antes de medir: así PC1 y las demás ya conocen sus direcciones MAC y esa búsqueda no se suma al RTT
conocer_mac() {
  local pc
  for pc in pc2 pc3 pc4 pc5; do en $pc ping -c 1 192.168.8.10 >/dev/null; done
}

cristian() {
  local inicio pc
  conocer_mac
  inicio=$(en_cinco_segundos)
  for pc in pc2 pc3 pc4 pc5; do capturar $pc cristian 8801 10; done
  en pc1 python cristian.py --segundos 10 &
  for pc in pc2 pc3 pc4 pc5; do en $pc python cristian.py --inicio "$inicio" & done
  wait
  unir cristian pc2 pc3 pc4 pc5
}

berkeley() {
  local inicio pc
  conocer_mac
  inicio=$(en_cinco_segundos)
  capturar pc1 berkeley 8802 10
  for pc in $PCS; do en $pc python berkeley.py --inicio "$inicio" & done
  wait
  sleep 3
  unir berkeley pc1
}

# En Lamport y vectores cada PC captura solo lo que recibe, así cada mensaje aparece una vez
chat() {
  local nombre=$1 puerto=$2 inicio pc
  inicio=$(en_cinco_segundos)
  for pc in $PCS; do capturar $pc "$nombre" "$puerto" 10 -Q in; done
  for pc in $PCS; do en $pc python "$nombre.py" --inicio "$inicio" & done
  wait
  en pc1 python "$nombre.py" --analizar
  sleep 5
  # shellcheck disable=SC2086
  unir "$nombre" $PCS
}
lamport() { chat lamport 8803; }
vectores() { chat vectores 8804; }

latencia() {
  local protocolo inicio
  en switch python switch.py variable
  for protocolo in udp tcp; do
    conocer_mac
    inicio=$(en_cinco_segundos)
    capturar pc5 "latencia_$protocolo" 8801 30
    en pc1 python cristian.py --segundos 28 &
    en pc5 python cristian.py --inicio "$inicio" --protocolo $protocolo --rondas 60 --pausa 0.2 --resumen &
    sleep 12
    en switch python switch.py pico
    sleep 1
    en switch python switch.py fin_pico
    wait
    sleep 2
    unir "latencia_$protocolo" pc5
  done
  en switch python switch.py fija
}

fase() {
  echo "===== $1 ====="
  "$1" 2>&1 | tee "resultados/$1.txt"
}

mkdir -p resultados/partes
docker compose up -d --build
trap 'en pc1 chown -R "$(id -u):$(id -g)" /resultados' EXIT
en switch python switch.py fija

case "${1:-todo}" in
  todo) for f in red cristian berkeley lamport vectores latencia; do fase $f; done ;;
  red | cristian | berkeley | lamport | vectores | latencia) fase "$1" ;;
  *) echo "Uso: ./ejecutar.sh [red|cristian|berkeley|lamport|vectores|latencia|todo]"; exit 1 ;;
esac
