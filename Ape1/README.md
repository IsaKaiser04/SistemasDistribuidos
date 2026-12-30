# APE 1. Arquitecturas de sistemas distribuidos

Comparamos cuatro arquitecturas (cliente-servidor, peer-to-peer, multicapa y microservicios) y dibujamos un diagrama de cada una en Draw.io.

**Grupo 4:** Kevin Nole, Jasiel Quezada, Viviana Córdova e Isauro Rivera

**Docente:** José O. Guamán Q.

| Archivo | Contenido |
|---|---|
| [`APE1_Grupo4.pdf`](APE1_Grupo4.pdf) | Informe del grupo: matriz comparativa, diagramas, preguntas de control y conclusiones |

## Resumen

| Criterio | Cliente-servidor | Peer-to-peer | Multicapa | Microservicios |
|---|---|---|---|---|
| Estructura | Cliente y servidor | Cada nodo es cliente y servidor | Presentación, negocio y datos | Gateway y servicios |
| Escala | Horizontal o vertical | Con cada nodo que entra | Carga repartida entre capas | Por servicio |
| Si falla una parte | Los clientes pierden el acceso | Los demás nodos siguen | La capa media afecta a los clientes | Solo falla ese servicio |
| Ejemplo | TaskMaster | Bitcoin | Sistema de matrículas | Deuna |

Es una práctica de investigación, sin código ejecutable.
