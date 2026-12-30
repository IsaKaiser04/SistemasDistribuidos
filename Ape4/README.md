# APE 4. Comunicación entre procesos (IPC) y red

Un sistema que asigna pedidos de reparto a tres nodos de trabajo (workers). Los procesos del mismo equipo se comunican con colas, y los pedidos se envían a los workers por sockets TCP. Para elegir el worker se puede consultar a un modelo de IA o usar una regla fija.

**Integrantes:** Marco Castillo, Viviana Córdova, Isauro Rivera y Ariel Tandazo

**Docente:** José O. Guamán Q.

**Fechas:** 13 y 16 de octubre de 2026

El código de esta carpeta es la versión de Ariel Tandazo, integrante del grupo.

| Archivo | Contenido |
|---|---|
| [`APE4_Distribuidos_sin_clave.pdf`](APE4_Distribuidos_sin_clave.pdf) | Informe del grupo sobre la práctica 4: procedimiento, preguntas de control y conclusiones |
| [`APE04_IPC_Red_Agente_IA/`](APE04_IPC_Red_Agente_IA) | Código del sistema |
| [`evidencias/`](evidencias) | Capturas del informe y resultados de una ejecución reciente |

## Cómo funciona

```text
productor --cola--> procesador --cola--> gateway --TCP--> worker W1, W2 o W3
                                            |
                                        agente_ia
```

| Archivo | Qué hace |
|---|---|
| `productor.py` | Genera los pedidos y los pone en una cola |
| `procesador.py` | Revisa que cada pedido sea válido y lo pasa a otra cola |
| `gateway.py` | Consulta la carga de los workers, pide una decisión y envía el pedido |
| `agente_ia.py` | Elige el worker con la IA o con una regla fija |
| `red.py` | Envía y recibe los mensajes por TCP |
| `worker.py` | Recibe los pedidos y los atiende uno por uno |
| `main.py` | Inicia todo el sistema |
| `config.json` | Dirección, puerto y posición de cada worker |

## Cómo ejecutarlo

Solo necesita Python 3.9 o superior, sin instalar librerías. En Windows se usa `python` en lugar de `python3`.

Desde la carpeta `Ape4/APE04_IPC_Red_Agente_IA`:

```bash
python3 main.py --locales --estrategia costo
```

Este comando inicia los tres workers en el mismo equipo y reparte 8 pedidos según la carga y la distancia de cada worker.

| Opción | Qué hace |
|---|---|
| `--estrategia costo` | Elige según la carga y la distancia |
| `--estrategia cercania` | Elige el worker más cercano, sin mirar la carga |
| `--estrategia ia` | Consulta a un modelo de IA. Necesita Ollama o un servidor compatible |

Para comprobar el flujo completo, la caída de un worker y la conexión con la IA usando un servidor simulado:

```bash
python3 prueba.py
```

Para comparar las dos reglas fijas con poca y mucha carga (tarda cerca de un minuto):

```bash
python3 comparar.py
```

## Resultado esperado

| Comando | Resultado |
|---|---|
| `main.py --locales --estrategia costo` | El resumen muestra 8 pedidos asignados y 8 terminados |
| `prueba.py` | Termina con `CORRECTO: las 3 pruebas pasaron.` |

## Evidencias

Resultados de una ejecución del 30 de diciembre de 2026, en una sola computadora y sin un modelo de IA real:

| Archivo | Qué muestra |
|---|---|
| [`1_pruebas.txt`](evidencias/ejecucion/1_pruebas.txt) | Las 3 pruebas: flujo completo, caída de un worker y conexión con una IA simulada |
| [`2_asignacion_por_costo.txt`](evidencias/ejecucion/2_asignacion_por_costo.txt) | 8 pedidos repartidos según la carga y la distancia: 3, 3 y 2 por worker |
| [`3_asignacion_por_cercania.txt`](evidencias/ejecucion/3_asignacion_por_cercania.txt) | Los mismos pedidos según la cercanía: 5, 2 y 1. El worker del centro recibe más |
| [`4_ia_no_disponible.txt`](evidencias/ejecucion/4_ia_no_disponible.txt) | Sin conexión con la IA, el sistema usa la regla de respaldo en los 8 pedidos |
| [`5_comparacion_de_reglas.txt`](evidencias/ejecucion/5_comparacion_de_reglas.txt) | Con mucha carga, la regla de costo baja la espera media de 2,83 a 2,18 segundos frente a la de cercanía |

Capturas del informe del grupo:

| Archivo | Qué muestra |
|---|---|
| [`1_cliente_tcp.png`](evidencias/informe/1_cliente_tcp.png) | Prueba de conexión TCP con el servidor de la carrera |
| [`2_conexion_modelo.png`](evidencias/informe/2_conexion_modelo.png) y [`3_modelo_elegido.png`](evidencias/informe/3_modelo_elegido.png) | Conexión con el modelo de IA de la carrera |
| [`4_primera_solicitud.png`](evidencias/informe/4_primera_solicitud.png) | Primera solicitud enviada al modelo |

## Si algo no responde

| Caso | Qué hacer |
|---|---|
| Dice que el puerto 7001 ya está en uso | Cerrar el worker u otro programa que esté usando ese puerto |
| La IA no responde | El sistema usa la regla `costo` como respaldo y lo avisa en el resumen |
