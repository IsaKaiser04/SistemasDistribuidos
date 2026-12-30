# APE 2. Comunicación cliente-servidor con archivos

Un cliente y un servidor en Python se comunican por medio de dos archivos de texto. El objetivo es desarrollar cada componente por separado: el cliente no conoce el código del servidor, solo los archivos de entrada y salida.

**Estudiante:** Isauro Rivera

**Docente:** José O. Guamán Q.

**Fechas:** 6 y 9 de octubre de 2026

| Archivo | Contenido |
|---|---|
| [`Rivera Isauro_ Ape guia 2.pdf`](<Rivera  Isauro_ Ape guia 2.pdf>) | Informe: procedimiento, capturas y preguntas de control |
| [`servidor.py`](Practica2_ClienteServidor/servidor/servidor.py) | Lee los mensajes y escribe las respuestas |
| [`cliente.py`](Practica2_ClienteServidor/cliente/cliente.py) | Pide un mensaje, lo envía y muestra la respuesta |
| [`compartido/`](Practica2_ClienteServidor/compartido) | Archivos de texto que usan los dos programas para comunicarse |
| [`evidencias/`](evidencias) | Capturas del informe y resultados de una ejecución reciente |

## Cómo funciona

```text
cliente.py  --- mensaje --->    entrada_servidor.txt  --->  servidor.py
cliente.py  <-- respuesta ---   salida_servidor.txt   <---  servidor.py
```

1. El cliente escribe el mensaje en `entrada_servidor.txt`.
2. El servidor revisa ese archivo cada segundo. Si el mensaje cambió, lo pasa a mayúsculas y cuenta los caracteres.
3. El servidor guarda la respuesta en `salida_servidor.txt`.
4. El cliente revisa ese archivo cada medio segundo, hasta 10 segundos, y muestra la respuesta.

## Cómo ejecutarlo

Solo necesita Python 3, sin instalar librerías. En Windows se usa `python` en lugar de `python3`.

1. Abrir una terminal en la carpeta `Ape2/Practica2_ClienteServidor` e iniciar el servidor:

   ```bash
   python3 servidor/servidor.py
   ```

2. Abrir otra terminal en la misma carpeta e iniciar el cliente:

   ```bash
   python3 cliente/cliente.py
   ```

3. Escribir en el cliente los tres mensajes de la tabla siguiente, uno por uno.
4. Abrir los archivos de la carpeta `compartido` para ver el último mensaje y su respuesta.
5. Para terminar, escribir `salir` en el cliente y presionar `Ctrl + C` en el servidor.

## Resultado esperado

| Mensaje enviado | Respuesta del servidor |
|---|---|
| Hola Soy Isauro | `PROCESADO: [HOLA SOY ISAURO] \| Longitud: 15 caracteres` |
| PROBANDO MI SERVIDOR | `PROCESADO: [PROBANDO MI SERVIDOR] \| Longitud: 20 caracteres` |
| Al parecer funciona bien | `PROCESADO: [AL PARECER FUNCIONA BIEN] \| Longitud: 24 caracteres` |

## Evidencias

| Archivo | Qué muestra |
|---|---|
| [`1_tres_mensajes.png`](evidencias/informe/1_tres_mensajes.png) | Captura del informe: los tres mensajes en el servidor y el cliente |
| [`2_primer_mensaje.png`](evidencias/informe/2_primer_mensaje.png), [`3_segundo_mensaje.png`](evidencias/informe/3_segundo_mensaje.png) y [`4_tercer_mensaje.png`](evidencias/informe/4_tercer_mensaje.png) | Capturas del informe: los archivos de entrada y salida después de cada mensaje |
| [`1_servidor.txt`](evidencias/ejecucion/1_servidor.txt) y [`2_cliente.txt`](evidencias/ejecucion/2_cliente.txt) | Lo que mostraron los dos programas en una ejecución del 30 de diciembre de 2026 |
| [`3_archivos_compartidos.txt`](evidencias/ejecucion/3_archivos_compartidos.txt) | Contenido de los archivos después de cada mensaje, en esa misma ejecución |

## Si algo no responde

| Caso | Qué pasa | Qué hacer |
|---|---|---|
| El servidor está apagado | El cliente espera 10 segundos y muestra `Timeout` | Iniciar el servidor y enviar otro mensaje |
| Se repite el mismo mensaje | El servidor no lo procesa otra vez y el cliente muestra `Timeout` | Enviar un mensaje distinto |
| El mensaje está vacío | El cliente pide un mensaje válido | Escribir un texto |

## Limitaciones

- Los dos programas deben usar la misma carpeta, así que no se comunican por red.
- Si varios clientes escriben a la vez, un mensaje puede reemplazar a otro.
- La respuesta puede tardar alrededor de un segundo, porque los programas revisan los archivos cada cierto tiempo.
