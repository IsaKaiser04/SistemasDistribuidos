# APE 11. Tolerancia a fallas bizantinas

Un nodo bizantino sigue funcionando, pero envía información contradictoria: le dice SI a unos nodos y NO a otros. En esta práctica los nodos votan una decisión, algunos mienten, y se comprueba cuándo los honestos logran ponerse de acuerdo.

**Estudiante:** Isauro Rivera

**Docente:** José O. Guamán Q.

**Fechas:** 8 y 11 de diciembre de 2026

| Archivo | Contenido |
|---|---|
| [`Rivera_Isauro_APE11.pdf`](Rivera_Isauro_APE11.pdf) | Informe: procedimiento, resultados, preguntas de control, conclusiones, bibliografía y declaración de uso de IA |
| [`Sistema_Plataforma_de_Cursos_Microservicios/`](Sistema_Plataforma_de_Cursos_Microservicios) | Código del sistema |
| [`evidencias/`](evidencias) | Capturas del informe y resultados de una ejecución reciente |

## Cómo funciona

El consenso se agregó al API Gateway de una plataforma de cursos con microservicios, que se desarrolló en grupo en la primera unidad. Los 4 nodos se simulan dentro del gateway.

1. Los nodos eligen un coordinador con el algoritmo Bully. Gana el nodo 4, que tiene el número más alto.
2. Cada nodo envía su voto a los demás. Los honestos envían el mismo a todos, y los bizantinos envían votos distintos.
3. Cada nodo honesto decide solo si junta 3 votos iguales, que es el quórum con 4 nodos. Si no, queda en `SIN_DECISION`.
4. El coordinador anuncia la decisión final.

| Archivo | Qué hace |
|---|---|
| [`bully.js`](Sistema_Plataforma_de_Cursos_Microservicios/api-gateway/src/modules/consenso/bully.js) | Elección del coordinador |
| [`bft.js`](Sistema_Plataforma_de_Cursos_Microservicios/api-gateway/src/modules/consenso/bft.js) | Votación, nodos bizantinos y evaluación |
| [`index.js`](Sistema_Plataforma_de_Cursos_Microservicios/api-gateway/src/index.js) | Direcciones `/consenso` del gateway |
| [`grafica-bft/`](Sistema_Plataforma_de_Cursos_Microservicios/herramientas/grafica-bft) | Programa en Java que dibuja la gráfica |

## Cómo ejecutarlo

Para probar el consenso basta con el API Gateway. Se necesita Node.js 18 o superior. Desde la carpeta `Ape11/Sistema_Plataforma_de_Cursos_Microservicios/api-gateway`:

```bash
cp .env.example .env
npm install
npm start
```

En otra terminal se hacen las pruebas:

| Prueba | Comando |
|---|---|
| Ver el coordinador | `curl http://localhost:4000/consenso/estado` |
| Desactivar el nodo 4 | `curl -X PUT http://localhost:4000/consenso/nodos/4 -H 'Content-Type: application/json' -d '{"activo":false}'` |
| Repetir la elección | `curl -X POST http://localhost:4000/consenso/eleccion` |
| Votar sin nodos bizantinos | `curl -X POST http://localhost:4000/consenso/votacion -H 'Content-Type: application/json' -d '{"bizantinos":[],"rondas":3,"semilla":21}'` |
| Votar con 2 nodos bizantinos | `curl -X POST http://localhost:4000/consenso/votacion -H 'Content-Type: application/json' -d '{"bizantinos":[2,3],"rondas":5,"semilla":1796988440344}'` |
| Comparar los escenarios | `curl "http://localhost:4000/consenso/evaluacion?rondas=20&semilla=11"` |

Los mensajes entre los nodos aparecen en la terminal del gateway. Antes de votar hay que activar otra vez el nodo 4, con `true` en lugar de `false`, y repetir la elección. Para terminar se presiona `Ctrl + C`.

### Gráfica

Se necesita Java 17 y Maven. Con el gateway encendido, desde `Ape11/Sistema_Plataforma_de_Cursos_Microservicios/herramientas/grafica-bft`:

```bash
curl -s "http://localhost:4000/consenso/evaluacion.csv?rondas=20&semilla=11" -o evaluacion.csv
mvn -q compile exec:java -Dexec.args="evaluacion.csv grafica_consenso.png"
```

### Sistema completo

Con Docker se levanta toda la plataforma, incluido el gateway en el puerto 4000. Desde `Ape11/Sistema_Plataforma_de_Cursos_Microservicios`:

```bash
docker compose --profile evaluaciones up --build -d
```

Para detenerla: `docker compose --profile evaluaciones down`. Si el gateway ya estaba encendido con `npm start`, hay que cerrarlo antes, porque usan el mismo puerto.

## Resultado esperado

Con la misma semilla los resultados siempre son iguales:

| Nodos | Bizantinos | ¿Cumple N ≥ 3f+1? | Rondas con consenso |
|---|---|---|---|
| 4 | 0 | Sí | 20 de 20 |
| 4 | 1 | Sí | 20 de 20 |
| 4 | 2 | No | 13 de 20 |
| 7 | 2 | Sí | 20 de 20 |
| 7 | 3 | No | 9 de 20 |

N es la cantidad de nodos y f la cantidad de bizantinos. Cuando se cumple la condición, siempre hay acuerdo. Cuando no se cumple, depende de cómo mientan los nodos bizantinos.

Si se desactiva el nodo 4 y se repite la elección, el coordinador pasa a ser el nodo 3.

## Evidencias

| Carpeta | Qué contiene |
|---|---|
| [`informe/`](evidencias/informe) | Capturas del informe: contenedores, elección del coordinador, estado de los nodos y gráfica |
| [`ejecucion/`](evidencias/ejecucion) | Resultados de una ejecución del 30 de diciembre de 2026: elección, caída del coordinador, votaciones, evaluación y gráfica |

Los resultados de las votaciones y de la evaluación son iguales a los del informe.

El código también está en la rama [`ape11`](https://github.com/IsaKaiser04/Sistema_Plataforma_de_Cursos_Microservicios/tree/ape11) del repositorio original.
