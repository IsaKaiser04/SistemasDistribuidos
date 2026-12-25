# APE 09 – Algoritmos de exclusión mutua distribuida

Universidad Nacional de Loja · Carrera de Computación · Sistemas Distribuidos, Unidad 2  
Estudiante: Isauro Rivera

Implementación de los tres algoritmos de la guía APE 09 mediante procesos Python y colas de mensajes de `multiprocessing`. Esta versión reconstruye el código a partir del documento de la práctica; no es una copia recuperada de los archivos históricos.

## Ejecución con Docker

Requisitos: Docker Engine y Docker Compose v2.

```bash
docker compose build
docker compose run --rm ape09
```

Seleccionar 1 (Servidor Centralizado), 2 (Ricart y Agrawala), o 3 (Anillo de Token). El menú ejecuta una alternativa y finaliza. Repetir el comando para otra opción.

También se puede ejecutar cada algoritmo sin menú:

```bash
docker compose run --rm ape09 python algoritmos_exclusion.py 1
docker compose run --rm ape09 python algoritmos_exclusion.py 2
docker compose run --rm ape09 python algoritmos_exclusion.py 3
```

## Experimento de inanición

```bash
docker compose run --rm ape09 python experimento_inanicion.py
docker compose run --rm ape09 python experimento_inanicion.py --retener
```

En el primer escenario el nodo 0 solicita acceso continuamente pero respeta el turno del token. Los tres nodos deben acceder tres veces a la sección crítica. En el segundo se simula una retención indebida temporal por el nodo 0 y se observa el aumento de espera. Una prueba finita no demuestra inanición indefinida; la retención permanente impediría el progreso.

## Ejecución local (alternativa)

No requiere instalar paquetes externos. Python 3.8 o superior.

```bash
python3 algoritmos_exclusion.py
python3 experimento_inanicion.py
```

Agregar `--rapido` a cualquiera de los scripts para reducir los retardos en pruebas.

## Implementación

- Centralizado: un proceso servidor administra la cola de solicitudes y los mensajes REQUEST, GRANT y RELEASE.
- Ricart y Agrawala: cada proceso mantiene su estado, reloj lógico de Lamport y respuestas diferidas. Los mensajes se procesan también durante RELEASED y HELD; los nodos que finalizan sus rondas siguen respondiendo hasta que todos terminan. Esto evita bloqueos de la versión de la guía por dejar solicitudes sin atender.
- Anillo: tres procesos intercambian un único TOKEN de forma circular; el acceso normal es aleatorio, como en la guía.
- Cada algoritmo ejecuta dos rondas por nodo; en el anillo una ronda no implica necesariamente entrada a la sección crítica.
- Docker contiene el laboratorio completo. Los nodos son procesos independientes dentro de un contenedor, no máquinas ni contenedores separados. Las colas simulan canales de comunicación y los retardos simulan esperas; no hay red distribuida real ni tolerancia a caídas.
- Los resultados de nuevas ejecuciones pueden variar debido a los retardos aleatorios.
- El código reconstruido corrige errores de formato y coordinación del ejemplo; no se afirma que coincida exactamente con la versión entregada originalmente.
