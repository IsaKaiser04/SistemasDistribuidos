# APE 6. Microservicios con RabbitMQ y Spring Boot

Un sistema que recibe los datos de tres vehículos, procesa la ubicación y las alertas, los guarda en una base de datos y permite consultarlos desde una API REST. Continúa el trabajo del [APE 5](../Ape5).

**Integrantes:** Viviana Córdova, Marco Castillo, Isauro Rivera y Ariel Tandazo

**Docente:** José O. Guamán Q.

**Fechas:** 27 y 30 de octubre de 2026

| Archivo | Contenido |
|---|---|
| [`APE06_Informe_Grupal.pdf`](APE06_Informe_Grupal.pdf) | Informe del grupo: versión grupal, capturas, preguntas de control, conclusiones y declaración de uso de IA |
| [`microservicios/`](microservicios) | Código de la versión individual |
| [`evidencias/`](evidencias) | Capturas y resultados de las dos versiones |

## Dos versiones del mismo trabajo

Las dos versiones consumen las colas de RabbitMQ, reenvían las alertas a una cola de notificaciones y tienen una API REST. La diferencia es cómo están divididas.

| | Versión grupal | Versión individual |
|---|---|---|
| Dónde está | En el informe | En la carpeta `microservicios` |
| Organización | Una sola aplicación, `fleet-monitor` | Cuatro servicios separados |
| Base de datos | H2 | H2 guardada en un archivo |
| Entrada a la API | Directa a la aplicación | Por un gateway |

El resto de este README explica la versión individual.

## Cómo funciona

```text
producer --> RabbitMQ --> processor --> RabbitMQ --> storage --> H2
                              |                         |
                              +------> gateway <--------+
                                          |
                                       usuario
```

| Servicio | Qué hace | Puerto |
|---|---|---|
| `producer-service` | Simula los vehículos con MQTT y pasa la ubicación y las alertas a RabbitMQ | 1883 |
| `processor-service` | Revisa los datos, prepara las alertas y los envía a `storage-service` y a `cola.notificaciones` | 8082 |
| `storage-service` | Guarda la ubicación y las alertas, y responde las consultas | 8083 |
| `gateway-service` | Es la entrada única: envía cada consulta al servicio que corresponde | 8080 |

RabbitMQ se inicia junto con `processor-service` y usa los puertos 5672 y 15672. Hay alerta si la temperatura pasa de 4 °C o el combustible baja del 20 %.

## Cómo ejecutarlo en una sola computadora

Se necesita Docker con Docker Compose. Desde la carpeta `Ape6/microservicios`:

```bash
(cd processor-service && docker compose up --build -d)
(cd storage-service && docker compose up --build -d)
(cd producer-service && docker compose up --build -d)
(cd gateway-service && docker compose up --build -d)
```

Para enviar una alerta de temperatura y otra de combustible:

```bash
docker exec producer_simulador python prueba_alertas.py
```

Para terminar, ejecutar `docker compose down` en cada una de las cuatro carpetas.

### Sin Docker para los servicios

Se necesita Java 17, Maven y Python 3. Docker se usa solo para RabbitMQ y Mosquitto. Cada bloque va en una terminal, desde la carpeta `Ape6/microservicios`:

```bash
cd processor-service
docker compose up -d rabbitmq
mvn spring-boot:run
```

```bash
cd storage-service
mvn spring-boot:run
```

```bash
cd gateway-service
mvn spring-boot:run
```

```bash
cd producer-service
docker compose up -d mosquitto
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python mqtt_rabbitmq_bridge.py
```

```bash
cd producer-service
.venv/bin/python prueba_alertas.py
.venv/bin/python simulador_sensores.py --rondas 2
```

## Resultado esperado

| Consulta | Qué debe responder |
|---|---|
| http://localhost:8080/gateway/health | Los tres servicios en `UP` |
| http://localhost:8080/api/processor/stats | Cuántos datos y alertas se procesaron |
| http://localhost:8080/api/fleet/status | Cantidad de vehículos, registros y alertas |
| http://localhost:8080/api/fleet/vehicle/VH-001/telemetria | Las últimas 20 ubicaciones del vehículo VH-001 |
| http://localhost:8080/api/fleet/alerts | Las últimas 20 alertas |
| http://localhost:15672 | Panel de RabbitMQ. Usuario `flota` y clave `flota123`, solo para esta práctica |

Si se apaga `storage-service`, el gateway responde que el servicio no está disponible. Al iniciarlo de nuevo, los datos guardados siguen ahí.

## Evidencias

| Carpeta | Qué contiene |
|---|---|
| [`version_grupal/`](evidencias/version_grupal) | Capturas del informe, tomadas el 6 de noviembre de 2026: suscriptor, puente, simulador, registros en SQLite, Spring Boot y API REST |
| [`version_individual/`](evidencias/version_individual) | Resultados en texto de una prueba del 30 de diciembre de 2026 en una sola computadora, sin Docker para los servicios |

| Resultado de la versión individual | Qué muestra |
|---|---|
| [`productor_y_puente.txt`](evidencias/version_individual/productor_y_puente.txt) | Datos publicados y cola a la que se envía cada uno |
| [`procesamiento_y_guardado.txt`](evidencias/version_individual/procesamiento_y_guardado.txt) | Datos procesados y guardados |
| [`colas_rabbitmq.txt`](evidencias/version_individual/colas_rabbitmq.txt) | Las seis colas y las 5 alertas en `cola.notificaciones` |
| [`api_estado.txt`](evidencias/version_individual/api_estado.txt) | Servicios en `UP`, 7 ubicaciones y 5 alertas guardadas |
| [`api_telemetria_y_alertas.txt`](evidencias/version_individual/api_telemetria_y_alertas.txt) | Ubicaciones de VH-001 y detalle de las alertas |

## Cómo ejecutarlo en cuatro computadoras

Las computadoras deben estar en la misma red. En cada carpeta que lo necesita, copiar `.env.example` como `.env` y cambiar las IP:

| Servicio | Variable | Valor |
|---|---|---|
| `producer-service` y `storage-service` | `RABBITMQ_HOST` | IP de la computadora con `processor-service` |
| `gateway-service` | `PROCESSOR_URL` | `http://IP_DEL_PROCESSOR:8082` |
| `gateway-service` | `STORAGE_URL` | `http://IP_DEL_STORAGE:8083` |

Después, ejecutar `docker compose up --build -d` en cada computadora. El firewall debe permitir los puertos de la tabla de servicios, y también 5672 y 15672 donde está RabbitMQ. En las consultas se cambia `localhost` por la IP de la computadora con `gateway-service`.

## Si algo no responde

| Caso | Qué hacer |
|---|---|
| Docker dice que un nombre ya está en uso | El APE 5 usa los mismos nombres. Ejecutar `docker compose down` en `Ape5/Monitoreo_Flota_MQTT_RabbitMQ` y repetir |
| `/gateway/health` muestra `DOWN` | Esperar unos segundos. En varias computadoras, revisar las IP y el firewall |
| El puente repite "RabbitMQ no disponible" | RabbitMQ todavía está iniciando, o la IP o el puerto 5672 no son correctos |
| Aparece `ACCESS_REFUSED` | El usuario y la clave de RabbitMQ deben ser `flota` y `flota123` |
| `processor-service` cuenta datos, pero la API no los muestra | `storage-service` no se conecta a RabbitMQ: revisar `RABBITMQ_HOST` |
| Un puerto está ocupado | Detener el Mosquitto o RabbitMQ instalado en el equipo |
