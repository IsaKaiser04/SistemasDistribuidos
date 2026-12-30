# APE 7. Algoritmos de sincronización

Estudiamos cómo varios procesos o hilos comparten un recurso sin interferir entre ellos. Comparamos los algoritmos de Peterson y Dekker, los mecanismos que se usan dentro de un mismo equipo y dos algoritmos para sistemas distribuidos.

**Integrantes:** Isauro Rivera, Marco Castillo, Ariel Tandazo y Viviana Córdova

**Docente:** José O. Guamán Q.

**Fechas:** 10 y 13 de noviembre de 2026

| Archivo | Contenido |
|---|---|
| [`APE7.pdf`](APE7.pdf) | Documento del grupo: definiciones, comparación de algoritmos, interpretación, preguntas de control, conclusiones y declaración de uso de IA |

## Resumen

### Peterson y Dekker

| Criterio | Peterson | Dekker |
|---|---|---|
| Procesos | 2 | 2 |
| Variables | Dos indicadores y un turno | Dos indicadores y un turno |
| Cómo decide quién entra | Cada proceso le da prioridad al otro | Un proceso retira su intención y espera su turno |
| Complejidad | Menor | Mayor |

### Mecanismos dentro de un mismo equipo

| Criterio | Mutex | Semáforo | Monitor | Spinlock |
|---|---|---|---|---|
| Espera | El hilo se bloquea | El hilo se bloquea | El hilo se bloquea | El hilo sigue revisando |
| Ventaja | No gasta CPU mientras espera | También sirve para ordenar procesos | La exclusión es automática | Muy rápido si la espera es corta |
| Desventaja | Puede causar deadlock | Es fácil equivocarse al usarlo | Depende del lenguaje | Gasta CPU mientras espera |
| Uso | Contadores y colas | Productor-consumidor | `synchronized` en Java | Núcleo de Linux |

### Algoritmos distribuidos

| Criterio | Lamport | Ricart-Agrawala |
|---|---|---|
| Mensajes por entrada, con N procesos | 3(N-1) | 2(N-1) |
| Ventaja | Atiende las solicitudes en orden | Necesita menos mensajes |
| Desventaja | Si un proceso falla, todo se detiene | Si un proceso falla, bloquea a los demás |

### Cuál conviene en cada caso

| Sistema | Elección | Motivo |
|---|---|---|
| Multicore | Mutex | El hilo que espera deja libre el núcleo |
| Distribuido | Ricart-Agrawala | Con 10 nodos usa 18 mensajes por entrada, y Lamport usa 27 |
| Tiempo real | Mutex con herencia de prioridad | La espera de una tarea urgente tiene un límite |

La implementación de Ricart-Agrawala está en el [APE 9](../Ape9).

## Cómo revisar este trabajo

Es una práctica de investigación, sin código ejecutable. En el documento:

| Tema | Páginas |
|---|---|
| Definiciones | 3 |
| Peterson y Dekker | 4 y 5 |
| Mutex, semáforo, monitor y spinlock | 6 y 7 |
| Lamport y Ricart-Agrawala | 7 |
| Tablas comparativas | 8 y 9 |
| Interpretación | 9 |
| Preguntas de control | 10 y 11 |
| Conclusiones y recomendaciones | 11 y 12 |
| Referencias | 12 |
| Declaración de uso de IA | 13 |
