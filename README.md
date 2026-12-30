# Portafolio de Sistemas Distribuidos

Este repositorio reúne los trabajos prácticos (APE) de la asignatura Sistemas Distribuidos. Cada carpeta tiene su informe, su README y, cuando la práctica lo pide, el código y las evidencias de su ejecución.

**Estudiante:** Isauro Michael Rivera Maldonado

**Docente:** José O. Guamán Q.

**Universidad Nacional de Loja**, carrera de Computación, sexto ciclo, 2026

**Documento del portafolio:** [`Portafolio_Sistemas_Distribuidos.pdf`](Portafolio_Sistemas_Distribuidos.pdf), con la descripción de cada APE, las conclusiones y la declaración de uso de IA.

## Contenido

El nombre de cada APE es un enlace a su carpeta.

### Unidad 1. Comunicación entre procesos y mensajería

| APE | Qué se hizo | Modalidad | Informe |
|---|---|---|---|
| [APE 1. Arquitecturas de sistemas distribuidos](Ape1) | Comparación de cuatro arquitecturas y sus diagramas | Grupal | [PDF](Ape1/APE1_Grupo4.pdf) |
| [APE 2. Comunicación cliente-servidor con archivos](Ape2) | Un cliente y un servidor en Python que se comunican con archivos de texto | Individual | [PDF](<Ape2/Rivera  Isauro_ Ape guia 2.pdf>) |
| [APE 3. Sincronización de procesos](Ape3) | Cinco simulaciones con semáforos y mutex, con página web | Grupal | [PDF](Ape3/APE03_Informe_Grupal.pdf) |
| [APE 4. Comunicación entre procesos y red](Ape4) | Asignación de pedidos con colas y sockets TCP | Grupal | [PDF](Ape4/APE4_Distribuidos_sin_clave.pdf) |
| [APE 5. Monitoreo de una flota con MQTT y RabbitMQ](Ape5) | Datos de tres vehículos enviados por MQTT y pasados a RabbitMQ | Grupal | [PDF](Ape5/APE5_Distribuidos.pdf) |
| [APE 6. Microservicios con RabbitMQ y Spring Boot](Ape6) | Procesamiento de los datos de la flota y consulta por una API REST | Grupal, con una versión individual | [PDF](Ape6/APE06_Informe_Grupal.pdf) |

### Unidad 2. Sincronización, coordinación y consenso

| APE | Qué se hizo | Modalidad | Informe |
|---|---|---|---|
| [APE 7. Algoritmos de sincronización](Ape7) | Investigación y comparación de ocho mecanismos | Grupal | [PDF](Ape7/APE7.pdf) |
| [APE 8. Sincronización de relojes](Ape8) | Cristian, Berkeley, Lamport y vectores de tiempo en cinco contenedores | Individual | [PDF](Ape8/Rivera_Isauro_APE8.pdf) |
| [APE 9. Exclusión mutua distribuida](Ape9) | Servidor centralizado, Ricart y Agrawala, y anillo de token | Individual | [PDF](Ape9/APE09_RiveraIsauro.pdf) |
| [APE 10. Elección de coordinador con Bully](Ape10) | Elección de un nuevo coordinador cuando falla el actual | Individual | [PDF](Ape10/Rivera_Isauro_Practica10.pdf) |
| [APE 11. Tolerancia a fallas bizantinas](Ape11) | Votación entre nodos cuando algunos envían información falsa | Individual, sobre un sistema hecho en grupo | [PDF](Ape11/Rivera_Isauro_APE11.pdf) |

Los integrantes de los trabajos grupales están en el README de cada APE.

## Tecnologías usadas

| Tecnología | Para qué se usó | APE |
|---|---|---|
| Python | Clientes, servidores, simuladores y algoritmos | 2, 3, 4, 5, 6, 8 y 9 |
| Java y Spring Boot | Simulaciones con hilos y microservicios | 3, 6 y 11 |
| Java sin framework | Algoritmo Bully | 10 |
| React con Vite, y Flask | Páginas web de las simulaciones | 3 |
| Node.js con Express | API Gateway y algoritmo de consenso | 11 |
| Sockets TCP y UDP | Mensajes entre procesos | 4 y 8 |
| MQTT con Mosquitto | Envío de los datos de los vehículos | 5 y 6 |
| RabbitMQ | Colas de mensajes entre servicios | 5, 6 y 11 |
| SQLite, H2 y PostgreSQL | Almacenamiento de datos | 5, 6 y 11 |
| Docker y Docker Compose | Ejecución de servicios y de varias computadoras simuladas | 3, 5, 6, 8, 9, 10 y 11 |
| Wireshark | Revisión de los paquetes de red | 8 |
| Draw.io y JFreeChart | Diagramas y gráfica de resultados | 1 y 11 |

## Requisitos

| Herramienta | Para qué APE |
|---|---|
| Python 3.9 o superior | 2, 3, 4, 5, 6 y 9 |
| Java 17 | 3, 6, 10 y 11 |
| Java 21 o superior | Solo el ejercicio 2 del APE 3 |
| Maven | 3, 6 y 11 |
| Node.js 18 o superior | 3 y 11 |
| Docker con Docker Compose | 5, 6 y 8. En los APE 3, 9, 10 y 11 es opcional |
| Wireshark | Solo para ver las capturas del APE 8 |

## Cómo ejecutar cada trabajo

Primero se descarga el repositorio:

```bash
git clone https://github.com/IsaKaiser04/SistemasDistribuidos.git
cd SistemasDistribuidos
```

Esta tabla muestra la forma más corta de probar cada uno. Los pasos completos y el resultado esperado están en su README.

| APE | Carpeta | Comando para empezar | Qué se debe ver |
|---|---|---|---|
| [APE 2](Ape2#cómo-ejecutarlo) | `Ape2/Practica2_ClienteServidor` | `python3 servidor/servidor.py`, y en otra terminal `python3 cliente/cliente.py` | El servidor responde cada mensaje en mayúsculas |
| [APE 3](Ape3#cómo-ejecutarlo) | `Ape3/ejercicio1` a `ejercicio5` | `mvn spring-boot:run` en el backend y `npm run dev` en el frontend. Cambia en los ejercicios 3 y 4 | Una página web con la simulación |
| [APE 4](Ape4#cómo-ejecutarlo) | `Ape4/APE04_IPC_Red_Agente_IA` | `python3 main.py --locales --estrategia costo` | 8 pedidos asignados y terminados |
| [APE 5](Ape5#cómo-ejecutarlo) | `Ape5/Monitoreo_Flota_MQTT_RabbitMQ` | `docker compose up -d`, y después los programas en Python | Datos guardados y alertas en RabbitMQ |
| [APE 6](Ape6#cómo-ejecutarlo-en-una-sola-computadora) | `Ape6/microservicios` | `docker compose up --build -d` en cada servicio | Los servicios en `UP` y la API con datos |
| [APE 8](Ape8#cómo-ejecutarlo) | `Ape8/Sincronizacion_Relojes` | `./ejecutar.sh cristian` | Los relojes quedan a menos de 1 ms de PC1 |
| [APE 9](Ape9#cómo-ejecutarlo) | `Ape9/lab_mutual_exclusion` | `python3 algoritmos_exclusion.py` | Un solo nodo a la vez en la sección crítica |
| [APE 10](Ape10#cómo-ejecutarlo) | `Ape10/Practica_Bully` | `javac -d out src/bully/*.java` y `java -cp out bully.Main` | P4 como nuevo coordinador |
| [APE 11](Ape11#cómo-ejecutarlo) | `Ape11/Sistema_Plataforma_de_Cursos_Microservicios/api-gateway` | `cp .env.example .env`, `npm install` y `npm start` | El nodo 4 como coordinador y las votaciones |

Los APE 1 y 7 son de investigación y no tienen código.

Varios trabajos usan los mismos puertos, así que conviene cerrar uno antes de iniciar otro. Los APE 5 y 6 también usan los mismos nombres de contenedores.

## Organización de las carpetas

```text
ApeN/
├── README.md       qué es, cómo se ejecuta y qué resultado da
├── informe en PDF
├── proyecto        código de la práctica, con el nombre propio de cada una
└── evidencias/     capturas del informe y resultados de ejecuciones
```

## Declaración de uso de IA

Se usaron herramientas de inteligencia artificial en las prácticas y en la preparación de este portafolio. El detalle por APE está en el [documento del portafolio](Portafolio_Sistemas_Distribuidos.pdf) y en el informe de cada práctica.

| Herramienta | En qué se usó |
|---|---|
| NotebookLM | Consulta de conceptos y apoyo en la redacción de los APE 1, 2, 3 y 11 |
| ChatGPT | Guía para desarrollar los ejercicios del APE 3 |
| Gemini | Organización del informe del APE 11 |
| Claude | Código, completo o en parte, de los APE 3, 8, 9, 10 y 11, una corrección en el APE 4, redacción total o parcial de los informes de los APE 6 al 11, y los README, las evidencias y el documento del portafolio |

Los informes de los APE 4 y 10 también declaran el uso de IA generativa para organizar el trabajo, aclarar conceptos y mejorar la redacción, sin indicar la herramienta.
