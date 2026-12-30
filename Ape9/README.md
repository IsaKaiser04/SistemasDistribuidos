# APE 9. Algoritmos de exclusión mutua distribuida

Tres nodos quieren usar el mismo recurso, llamado sección crítica (SC), y solo puede entrar uno a la vez. Probamos tres algoritmos que lo resuelven con mensajes: servidor centralizado, Ricart y Agrawala, y anillo de token.

**Estudiante:** Isauro Rivera

**Docente:** José O. Guamán Q.

**Fechas:** 24 y 27 de noviembre de 2026

| Archivo | Contenido |
|---|---|
| [`APE09_RiveraIsauro.pdf`](APE09_RiveraIsauro.pdf) | Informe: código, capturas, tabla de observaciones, experimento, preguntas de control y conclusiones |
| [`lab_mutual_exclusion/`](lab_mutual_exclusion) | Código en Python y configuración de Docker |
| [`evidencias/`](evidencias) | Capturas del informe y resultados de una ejecución reciente |

## Los tres algoritmos

| Criterio | Servidor centralizado | Ricart y Agrawala | Anillo de token |
|---|---|---|---|
| Quién da el permiso | Un servidor | Todos los demás nodos | Quien tiene el token |
| Mensajes por entrada, con N nodos | 3 | 2(N-1), es decir, 4 con 3 nodos | 1 por cada paso del token |
| Si algo falla | Si cae el servidor, nadie entra | Si cae un nodo, los demás quedan esperando | Si se pierde el token, todo se detiene |
| Orden de entrada | Por orden de llegada | Por reloj lógico y, si hay empate, por número de nodo | Por turno: 0, 1, 2 y vuelve a 0 |

Cada nodo es un proceso y las colas de Python hacen de red. Todo corre en un mismo equipo.

## Cómo ejecutarlo

Solo necesita Python 3.8 o superior, sin instalar librerías. Desde la carpeta `Ape9/lab_mutual_exclusion`:

```bash
python3 algoritmos_exclusion.py
```

El programa muestra un menú. Se elige 1, 2 o 3, y termina solo en menos de un minuto. Para probar otro algoritmo, se ejecuta de nuevo.

| Comando | Qué hace |
|---|---|
| `python3 algoritmos_exclusion.py 2` | Ejecuta el algoritmo 2 sin pasar por el menú |
| `python3 algoritmos_exclusion.py 2 --detalle` | Muestra también los mensajes REQUEST y REPLY |
| `python3 algoritmos_exclusion.py 2 --rapido` | Reduce los tiempos de espera |

También se puede ejecutar con Docker:

```bash
docker compose build
docker compose run --rm ape09
```

## Resultado esperado

- Después de cada `ENTRANDO` aparece el `SALIENDO` del mismo nodo, antes de que entre otro.
- En los algoritmos 1 y 2, cada nodo entra 2 veces. En el 3, cada nodo decide al azar si entra cuando recibe el token.
- El orden cambia en cada ejecución, porque los tiempos de espera son aleatorios.

## Experimento de inanición

Cambiamos el tiempo de espera del nodo 0 para que pida la sección crítica todo el tiempo, y medimos cuánto esperan los demás.

```bash
python3 experimento_inanicion.py
python3 experimento_inanicion.py --retener
```

| Escenario | Entradas por nodo | Espera máxima del nodo 0 | Nodo 1 | Nodo 2 |
|---|---|---|---|---|
| El nodo 0 respeta su turno | 3 | 2,64 s | 2,11 s | 1,83 s |
| El nodo 0 retiene el token 4 segundos | 3 | 2,24 s | 5,02 s | 5,65 s |

Aunque el nodo 0 pide siempre, no puede entrar dos veces seguidas, porque tiene que pasar el token. Cuando lo retiene, los otros esperan más, pero igual entran. Si lo retuviera para siempre, nadie más entraría.

## Evidencias

| Carpeta | Qué contiene |
|---|---|
| [`informe/`](evidencias/informe) | Las tres capturas del informe, una por algoritmo |
| [`ejecucion/`](evidencias/ejecucion) | Resultados en texto de una ejecución del 30 de diciembre de 2026: los tres algoritmos, los mensajes de Ricart y Agrawala, y el experimento |

## Relación con el informe

El código se reconstruyó a partir del que da la guía de la práctica, y usa los mismos nombres y mensajes en pantalla. Es el mismo que aparece en el informe. Tiene un cambio importante en Ricart y Agrawala: en la versión de la guía, un nodo no respondía mientras esperaba ni después de terminar, y a veces los demás quedaban bloqueados. Ahora responde hasta que todos terminan.
