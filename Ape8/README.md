# APE 8. Sincronización de relojes

Cinco computadoras tienen la hora distinta y deben ponerse de acuerdo. Dos algoritmos corrigen la hora (Cristian y Berkeley) y dos ordenan los eventos sin usar la hora (Lamport y vectores de tiempo).

**Estudiante:** Isauro Rivera

**Docente:** José O. Guamán Q.

**Fechas:** 17 y 20 de noviembre de 2026

| Archivo | Contenido |
|---|---|
| [`Rivera_Isauro_APE8.pdf`](Rivera_Isauro_APE8.pdf) | Informe: procedimiento, capturas, análisis, preguntas de control, conclusiones y declaración de uso de IA |
| [`Sincronizacion_Relojes/`](Sincronizacion_Relojes) | Código en Python y configuración de Docker |
| [`evidencias/`](evidencias) | Capturas del informe, resultados de cada fase y archivos de Wireshark |

## Cómo funciona

Todo corre en una sola computadora. Cada PC de la guía es un contenedor con su propia IP:

| Contenedor | IP | Papel | Demora de ida hacia PC1 |
|---|---|---|---|
| `pc1` | 192.168.8.10 | Servidor de tiempo y coordinador | |
| `pc2` | 192.168.8.11 | Cliente o esclavo | 2 ms |
| `pc3` | 192.168.8.12 | Cliente o esclavo | 10 ms |
| `pc4` | 192.168.8.13 | Cliente o esclavo | 20 ms |
| `pc5` | 192.168.8.14 | Cliente o esclavo | 40 ms |
| `switch` | | Agrega la demora de cada PC | |

Un contenedor no puede cambiar la hora de la computadora. Por eso cada PC tiene su propio reloj dentro del programa, atrasado o adelantado a propósito.

| Archivo | Qué hace |
|---|---|
| [`cristian.py`](Sincronizacion_Relojes/cristian.py) | Pide la hora a PC1 y suma medio RTT |
| [`berkeley.py`](Sincronizacion_Relojes/berkeley.py) | PC1 promedia los cinco relojes y reparte el ajuste |
| [`lamport.py`](Sincronizacion_Relojes/lamport.py) | Chat donde cada mensaje lleva un contador |
| [`vectores.py`](Sincronizacion_Relojes/vectores.py) | Mensajes con un vector para detectar concurrencia |
| [`comun.py`](Sincronizacion_Relojes/comun.py) | Direcciones, reloj de cada PC y formato de los mensajes |
| [`switch.py`](Sincronizacion_Relojes/switch.py) | Pone la demora de la red |
| [`unir_capturas.py`](Sincronizacion_Relojes/unir_capturas.py) | Junta las capturas de varias PC en un archivo |
| [`ejecutar.sh`](Sincronizacion_Relojes/ejecutar.sh) | Enciende las PC, ejecuta una fase y guarda su resultado |
| [`ver.sh`](Sincronizacion_Relojes/ver.sh) | Abre la captura de una fase en Wireshark |

## Cómo ejecutarlo

Se necesita Linux con Docker y Docker Compose. Wireshark se usa solo para ver las capturas. Desde la carpeta `Ape8/Sincronizacion_Relojes`:

| Fase | Comando | Qué se debe ver |
|---|---|---|
| Red | `./ejecutar.sh red` | `Pings respondidos: 20 de 20` |
| Cristian | `./ejecutar.sh cristian` | La diferencia con PC1 queda en menos de 1 ms |
| Berkeley | `./ejecutar.sh berkeley` | Las cinco PC terminan en `10:00:27` |
| Lamport | `./ejecutar.sh lamport` | El orden se cumple en 15 de 15 mensajes |
| Vectores | `./ejecutar.sh vectores` | `m1` y `m2` son concurrentes |
| Latencia | `./ejecutar.sh latencia` | El error sube a unos 80 ms durante el pico |

Con `./ejecutar.sh todo` se ejecutan todas, en unos tres minutos. La primera vez tarda más porque se construye la imagen.

Para ver los paquetes de una fase:

```bash
./ver.sh berkeley
```

Para ver la gráfica del RTT:

```bash
./ver.sh latencia_udp --grafica
```

Cada ejecución guarda sus resultados en `Sincronizacion_Relojes/resultados` y reemplaza los anteriores. Para apagar todo:

```bash
docker compose down
```

## Resultados

Son los de la ejecución del 30 de diciembre de 2026, la misma del informe:

| Fase | Resultado |
|---|---|
| Cristian | Los errores de hasta 7 minutos bajaron a menos de 0,11 ms |
| Berkeley | La hora acordada fue 10:00:24, con 0,209 ms de diferencia máxima |
| Lamport | 15 mensajes, todos con el contador del envío menor que el de la recepción |
| Vectores | `m1 = [0, 2, 0, 0, 0]` y `m2 = [1, 0, 0, 0, 0]` son concurrentes |
| Latencia | UDP usó 120 paquetes en 60 consultas y TCP usó 767 |

Cristian supone que la ida y la vuelta tardan lo mismo. En el pico la vuelta tarda 200 ms y la ida 40, y por eso el reloj queda con unos 80 ms de error.

## Evidencias

| Carpeta | Qué contiene |
|---|---|
| [`informe/`](evidencias/informe) | 17 capturas de pantalla, con el número de la fase en el nombre |
| [`ejecucion/`](evidencias/ejecucion) | Resultado de cada fase en texto y su captura `.pcap` para Wireshark |

## Si algo no funciona

| Caso | Qué hacer |
|---|---|
| Docker dice que la red se cruza con otra (`Pool overlaps`) | Otra red de Docker usa 192.168.8.x. Apagar ese proyecto con `docker compose down` |
| `permission denied` al ejecutar `./ejecutar.sh` | Usar `bash ejecutar.sh cristian` |
| La red de la casa usa 192.168.8.x | Cambiar las IP en `docker-compose.yml`, `comun.py` y `ejecutar.sh` |
| Wireshark no abre la captura | Ejecutar primero la fase con `./ejecutar.sh` |
