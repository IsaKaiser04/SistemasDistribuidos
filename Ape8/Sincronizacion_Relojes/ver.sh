#!/usr/bin/env bash
# Abre una captura en Wireshark.
#   ./ver.sh NOMBRE [filtro]      lista de paquetes, con una columna que muestra el mensaje completo
#   ./ver.sh NOMBRE --grafica     gráfica del RTT (Estadísticas > Gráficas de E/S), una por segundo
# Ejemplo: ./ver.sh berkeley 'ip.addr == 192.168.8.14'
set -euo pipefail
cd "$(dirname "$0")"
wireshark=${WIRESHARK:-wireshark}
captura="resultados/$1.pcap"

if [ "${2:-}" = "--grafica" ]; then
  # Se usa una configuración aparte para no cambiar la de tu Wireshark
  export WIRESHARK_CONFIG_DIR="$PWD/resultados/partes/wireshark"
  mkdir -p "$WIRESHARK_CONFIG_DIR"
  # Cada respuesta de PC1 trae el tiempo desde la solicitud, que es el RTT
  cat > "$WIRESHARK_CONFIG_DIR/io_graphs" <<'FIN'
"Enabled","RTT máximo","udp.srcport == 8801","#cc0000","Line","MAX(Y Field)","udp.time_delta","None","1"
"Enabled","RTT promedio","udp.srcport == 8801","#204a87","Line","AVG(Y Field)","udp.time_delta","None","1"
FIN
  exec "$wireshark" -r "$captura" -z io,stat
fi

# En TCP interesa ver la conexión (SYN, ACK, FIN), que está en la columna Info
ultima='"Mensaje","%Cus:data.text:0:R"'
[ "$1" = latencia_tcp ] && ultima='"Info","%i"'
exec "$wireshark" -r "$captura" -Y "${2:-udp || tcp}" -t r \
  -o data.show_as_text:TRUE \
  -o "gui.column.format:\"No.\",\"%m\",\"Time\",\"%t\",\"Source\",\"%s\",\"Destination\",\"%d\",\"Protocol\",\"%p\",$ultima"
