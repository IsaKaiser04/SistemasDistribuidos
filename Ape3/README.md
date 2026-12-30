# APE 3. Sincronización de procesos

Cinco simulaciones de hilos que comparten un recurso. En cada una usamos semáforos o mutex para evitar condiciones de carrera o para respetar un orden, y una página web muestra lo que hacen los hilos.

**Integrantes:** Marco Castillo, Viviana Córdova, Ariel Tandazo e Isauro Rivera

**Docente:** José O. Guamán Q.

**Fechas:** 6 y 9 de octubre de 2026

| Archivo | Contenido |
|---|---|
| [`APE03_Informe_Grupal.pdf`](APE03_Informe_Grupal.pdf) | Informe del grupo: procedimiento, capturas, preguntas de control y conclusiones |
| [`ejercicio1/`](ejercicio1) a [`ejercicio5/`](ejercicio5) | Código de cada ejercicio, con su propio README |
| [`evidencias/`](evidencias) | Capturas del informe, y capturas y resultados de una ejecución reciente |

## Ejercicios

| Ejercicio | Mecanismo | Qué se debe comprobar |
|---|---|---|
| [1. Estacionamiento](ejercicio1) | Semáforo contador | Nunca hay más de 4 vehículos dentro |
| [2. Cajero automático](ejercicio2) | Mutex | Con mutex, el saldo final siempre es $650 |
| [3. Fábrica de ensamblaje](ejercicio3) | Semáforos y mutex | El almacén nunca pasa de 5 piezas y todas se consumen |
| [4. Cruce de vehículos](ejercicio4) | Mutex y límite de 6 vehículos seguidos | Nunca cruzan en los dos sentidos a la vez |
| [5. Centro de impresión](ejercicio5) | Un semáforo por etapa | El orden siempre es diseño, revisión e impresión |

## Cómo ejecutarlo

Se necesita JDK 17, Maven y Node.js 18 o superior. El ejercicio 2 necesita JDK 21 o superior y el ejercicio 3 también usa Python 3.

Los ejercicios comparten puertos, así que hay que ejecutar uno a la vez. El backend y el frontend van en terminales distintas, cada uno desde su carpeta.

| Ejercicio | Backend | Frontend | Página |
|---|---|---|---|
| 1 | `mvn spring-boot:run` | `npm install` y `npm run dev` | http://localhost:5173 |
| 2 | `mvn spring-boot:run` | `npm install` y `npm run dev` | http://localhost:5173 |
| 3 | `mvn spring-boot:run` en `simulacion-service` y en `metricas-service` | `pip install -r requirements.txt` y `python3 app.py` en `frontend-flask` | http://localhost:5000 |
| 4 | `./gradlew bootRun` | `npm install` y `npm run dev` | http://localhost:5173 |
| 5 | `mvn spring-boot:run` | `npm install` y `npm run dev` | http://localhost:5174 |

Por ejemplo, para el ejercicio 1, desde la carpeta `Ape3`:

```bash
# Terminal 1
cd ejercicio1/backend
mvn spring-boot:run
```

```bash
# Terminal 2
cd ejercicio1/frontend
npm install
npm run dev
```

Para terminar, presionar `Ctrl + C` en cada terminal antes de pasar a otro ejercicio.

Si el equipo tiene Java 17, el ejercicio 2 se puede ejecutar indicando dónde está un JDK más nuevo, sin cambiar el Java del sistema:

```bash
JAVA_HOME=/ruta/al/jdk-21 mvn spring-boot:run
```

## Evidencias

Las capturas de la carpeta [`ejecucion/`](evidencias/ejecucion) son de las páginas funcionando el 30 de diciembre de 2026. Las de [`informe/`](evidencias/informe) son del informe del grupo.

| Ejercicio | Resultado obtenido | Ejecución | Informe |
|---|---|---|---|
| 1. Estacionamiento | Máximo 4 vehículos dentro | [En curso](evidencias/ejecucion/ejercicio1_en_curso.png), [final](evidencias/ejecucion/ejercicio1_final.png) y [datos](evidencias/ejecucion/ejercicio1.txt) | [Captura](evidencias/informe/1_estacionamiento.png) |
| 2. Cajero | $650 con mutex y un saldo incorrecto sin mutex | [Con y sin mutex](evidencias/ejecucion/ejercicio2_con_y_sin_mutex.png) y [datos](evidencias/ejecucion/ejercicio2.txt) | [Captura](evidencias/informe/2_cajero_con_y_sin_mutex.png) |
| 3. Fábrica | 10 piezas producidas y 10 consumidas | [En curso](evidencias/ejecucion/ejercicio3_en_curso.png), [final](evidencias/ejecucion/ejercicio3_final.png) y [datos](evidencias/ejecucion/ejercicio3.txt) | [En curso](evidencias/informe/3a_fabrica_en_curso.png), [final](evidencias/informe/3b_fabrica_final.png) y [bitácora](evidencias/informe/3c_fabrica_bitacora.png) |
| 4. Puente | En 83 lecturas nunca hubo vehículos en los dos sentidos | [Norte](evidencias/ejecucion/ejercicio4_cruza_norte.png), [sur](evidencias/ejecucion/ejercicio4_cruza_sur.png), [final](evidencias/ejecucion/ejercicio4_final.png) y [datos](evidencias/ejecucion/ejercicio4.txt) | [Norte](evidencias/informe/4a_puente_norte.png) y [sur](evidencias/informe/4b_puente_sur.png) |
| 5. Impresión | Orden correcto en 3 documentos, y bloqueo al quitar un `signal()` | [Orden correcto](evidencias/ejecucion/ejercicio5_orden_correcto.png), [sin signal](evidencias/ejecucion/ejercicio5_sin_signal.png) y [datos](evidencias/ejecucion/ejercicio5.txt) | [Correcto](evidencias/informe/5a_impresion_correcta.png), [sin signal de diseño](evidencias/informe/5b_impresion_sin_signal_diseno.png) y [sin signal de impresión](evidencias/informe/5c_impresion_sin_signal_impresion.png) |

En el ejercicio 2, la página del informe tiene otro diseño porque es de una versión distinta. Los resultados son los mismos.
