# APE 5. Monitoreo de una flota con MQTT y RabbitMQ

Simulamos tres vehículos que envían su ubicación, temperatura y nivel de combustible. Los datos llegan por MQTT, se guardan en SQLite y un puente en Python los pasa a RabbitMQ. De la temperatura y el combustible, el puente solo pasa las alertas.

**Integrantes:** Marco Castillo, Viviana Córdova, Isauro Rivera y Ariel Tandazo

**Docente:** José O. Guamán Q.

**Fechas:** 20 y 23 de octubre de 2026

| Archivo | Contenido |
|---|---|
| [`APE5_Distribuidos.pdf`](APE5_Distribuidos.pdf) | Informe del grupo: procedimiento, capturas, preguntas de control y conclusiones |
| [`Monitoreo_Flota_MQTT_RabbitMQ/`](Monitoreo_Flota_MQTT_RabbitMQ) | Código y configuración de Docker |
| [`evidencias/`](evidencias) | Capturas de la ejecución del 30 de octubre de 2026 |

## Cómo funciona

```text
simulador --> Mosquitto (MQTT) --> suscriptor --> SQLite
                     |
                     +-----------> puente ------> RabbitMQ
```

| Archivo | Qué hace |
|---|---|
| `simulador_sensores.py` | Publica los datos de los tres vehículos |
| `suscriptor_sqlite.py` | Guarda todos los datos y muestra las alertas |
| `mqtt_rabbitmq_bridge.py` | Pasa a RabbitMQ la ubicación y las alertas |
| `prueba_alertas.py` | Envía tres mensajes, y dos de ellos generan una alerta |
| `verificar_resultados.py` | Muestra cuántos datos se guardaron y las alertas |
| `docker-compose.yml` | Inicia Mosquitto y RabbitMQ |

| Dato | Cuándo pasa a RabbitMQ | Cola |
|---|---|---|
| Ubicación | Siempre | `cola.gps.telemetria` |
| Temperatura | Si pasa de 4 °C | `cola.alertas.temperatura` |
| Combustible | Si baja del 20 % | `cola.combustible.nivel` |

## Cómo ejecutarlo

Se necesita Docker con Docker Compose y Python 3. Todos los comandos se ejecutan desde la carpeta `Ape5/Monitoreo_Flota_MQTT_RabbitMQ`.

1. Iniciar Mosquitto y RabbitMQ, y esperar unos 15 segundos:

   ```bash
   docker compose up -d
   ```

2. Instalar las librerías, solo la primera vez:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

3. En una terminal, iniciar el suscriptor:

   ```bash
   .venv/bin/python suscriptor_sqlite.py
   ```

4. En otra terminal, iniciar el puente:

   ```bash
   .venv/bin/python mqtt_rabbitmq_bridge.py
   ```

5. En una tercera terminal, enviar las alertas de prueba, simular dos rondas de datos y revisar lo que se guardó:

   ```bash
   .venv/bin/python prueba_alertas.py
   .venv/bin/python simulador_sensores.py --rondas 2
   .venv/bin/python verificar_resultados.py
   ```

6. Para terminar, presionar `Ctrl + C` en el suscriptor y en el puente, y detener los contenedores:

   ```bash
   docker compose down
   ```

En Windows se usa `.venv\Scripts\python` en lugar de `.venv/bin/python`.

## Resultado esperado

| Dónde mirar | Qué debe aparecer |
|---|---|
| Suscriptor | Cada dato guardado, y `ALERTA` para la temperatura de 7 °C y el combustible de 15 % |
| Puente | El nombre de la cola a la que envía cada mensaje |
| `verificar_resultados.py` | 7 registros más en cada tabla. La base de datos incluida ya tiene 83 en cada una |
| Panel de RabbitMQ, en http://localhost:15672 | Las tres colas con mensajes. Usuario `flota` y clave `flota123`, solo para esta práctica local |

## Evidencias

| Captura | Qué muestra |
|---|---|
| [`1_mosquitto_sub.png`](evidencias/1_mosquitto_sub.png) | Datos de los tres vehículos recibidos por MQTT |
| [`2_sqlite.png`](evidencias/2_sqlite.png) | 6 registros en cada tabla y 3 alertas |
| [`3_alertas_suscriptor.png`](evidencias/3_alertas_suscriptor.png) | Suscriptor guardando datos y mostrando alertas |
| [`4_colas_rabbitmq.png`](evidencias/4_colas_rabbitmq.png) | Las tres colas: 6 mensajes de ubicación, 2 de temperatura y 1 de combustible |
| [`5_mensaje_temperatura.png`](evidencias/5_mensaje_temperatura.png) | Alerta de temperatura en RabbitMQ |
| [`6_mensaje_combustible.png`](evidencias/6_mensaje_combustible.png) | Alerta de combustible en RabbitMQ |
| [`7_mensaje_gps.png`](evidencias/7_mensaje_gps.png) | Mensaje de ubicación en RabbitMQ |

El informe también tiene capturas de otra versión hecha por el grupo, con archivos como `adaptador_puente.py` y alertas desde 5 °C. El código de esta carpeta es el de las capturas de `evidencias`.

## Si algo no responde

| Caso | Qué hacer |
|---|---|
| Docker dice que el nombre `mosquitto_broker` o `rabbitmq_broker` ya está en uso | El APE 6 usa los mismos nombres. Borrar esos contenedores con `docker rm -f mosquitto_broker rabbitmq_broker` y repetir el paso 1 |
| El puente no se conecta a RabbitMQ | Esperar unos segundos y volver a iniciarlo |
