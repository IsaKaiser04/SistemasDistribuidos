# APE 10. Elección de coordinador con el algoritmo Bully

Cinco procesos tienen un coordinador, que es P5. El programa simula que P5 falla y los demás eligen uno nuevo. Con este algoritmo gana el proceso activo con el número más alto.

**Estudiante:** Isauro Rivera

**Docente:** José O. Guamán Q.

**Fechas:** 1 y 4 de diciembre de 2026

| Archivo | Contenido |
|---|---|
| [`Rivera_Isauro_Practica10.pdf`](Rivera_Isauro_Practica10.pdf) | Informe: procedimiento, código, capturas, análisis de resultados, preguntas de control, conclusiones y declaración de uso de IA |
| [`Practica_Bully/`](Practica_Bully) | Código en Java y Dockerfile |
| [`evidencias/`](evidencias) | Capturas del informe y resultado de una ejecución reciente |

## Cómo funciona

1. P5 es el coordinador y se desactiva para simular la falla.
2. P2 detecta que no hay coordinador y envía `ELECTION` a P3, P4 y P5.
3. P3 y P4 responden `OK`. P5 no responde.
4. P4 es el mayor de los activos, así que continúa la elección y pregunta a P5, que tampoco responde.
5. P4 se declara coordinador y envía `COORDINATOR` a P1, P2 y P3.

| Archivo | Qué hace |
|---|---|
| [`Proceso.java`](Practica_Bully/src/bully/Proceso.java) | Guarda el número, el estado y el rol de cada proceso |
| [`AlgoritmoBully.java`](Practica_Bully/src/bully/AlgoritmoBully.java) | Realiza la elección y registra los mensajes |
| [`Main.java`](Practica_Bully/src/bully/Main.java) | Crea los cinco procesos, simula la falla de P5 e inicia la elección |
| [`ComparacionProcesos.java`](Practica_Bully/src/bully/ComparacionProcesos.java) | Repite la elección con 5, 10, 20 y 50 procesos, y mide mensajes y tiempo |

Los procesos son objetos dentro de un mismo programa. Los mensajes se simulan y se muestran en pantalla, no viajan por una red.

## Cómo ejecutarlo

Se necesita JDK 17. Desde la carpeta `Ape10/Practica_Bully`:

```bash
javac -d out src/bully/*.java
java -cp out bully.Main
```

También se puede ejecutar con Docker:

```bash
docker build -t bully-app .
docker run --rm bully-app
```

El programa termina solo, sin pedir datos.

Para comparar distintas cantidades de procesos, después de compilar:

```bash
java -cp out bully.ComparacionProcesos
```

## Resultado esperado

El resultado es el mismo en cada ejecución:

| Qué mirar | Resultado |
|---|---|
| Nuevo coordinador | P4 |
| Estado final de P5 | `INACTIVO` |
| Total que muestra el programa | 12 líneas en el registro de mensajes |

El registro se reparte así:

| Tipo | Cantidad | Entre quiénes |
|---|---|---|
| `ELECTION` | 4 | P2 a P3, P4 y P5, y P4 a P5 |
| `OK` | 2 | P3 y P4 a P2 |
| `COORDINATOR` | 3 | P4 a P1, P2 y P3 |
| Anuncio a todos | 1 | Es el aviso general de P4, antes de los tres envíos |
| Sin respuesta | 2 | Indican que P5 no contestó |

Los mensajes enviados son 9. Las otras 3 líneas son avisos del programa.

### Comparación con más procesos

Siempre falla el proceso con el número más alto y P2 inicia la elección:

| Procesos | Nuevo coordinador | Mensajes enviados | Tiempo (µs) |
|---|---|---|---|
| 5 | P4 | 9 | 9,4 |
| 10 | P9 | 24 | 19,2 |
| 20 | P19 | 54 | 38,4 |
| 50 | P49 | 144 | 97,2 |

Los mensajes son iguales en cada ejecución. El tiempo cambia según la computadora y no incluye el de una red, porque los procesos están en el mismo programa.

## Evidencias

| Archivo | Qué muestra |
|---|---|
| [`1_version_java.png`](evidencias/informe/1_version_java.png) | Captura del informe: versión de Java |
| [`2_eleccion.png`](evidencias/informe/2_eleccion.png) | Captura del informe: falla de P5 y elección de P4 |
| [`3_resumen_mensajes.png`](evidencias/informe/3_resumen_mensajes.png) | Captura del informe: registro de mensajes |
| [`ejecucion_bully.txt`](evidencias/ejecucion/ejecucion_bully.txt) | Resultado completo de una ejecución del 30 de diciembre de 2026, igual al de las capturas |
| [`comparacion_procesos.txt`](evidencias/ejecucion/comparacion_procesos.txt) | Comparación con 5, 10, 20 y 50 procesos, del 30 de diciembre de 2026 |
