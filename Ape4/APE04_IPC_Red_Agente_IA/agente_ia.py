"""Agente que decide a que worker se asigna cada pedido.

La IA se consulta por HTTP con la API de chat de Ollama o con una compatible con
OpenAI (Open WebUI). Se configura con variables de entorno:

    IA_URL      http://127.0.0.1:11434/api/chat  (valor por defecto)
                https://servidor/api/chat/completions  (compatible con OpenAI)
    IA_MODELO   llama3.2 (valor por defecto)
    IA_API_KEY  solo si el servidor la exige
"""
import json
import os
import urllib.request

URL = os.getenv("IA_URL", "http://127.0.0.1:11434/api/chat")
MODELO = os.getenv("IA_MODELO", "llama3.2")
API_KEY = os.getenv("IA_API_KEY", "")
TIMEOUT = float(os.getenv("IA_TIMEOUT", "60"))

INSTRUCCIONES = (
    "Asignas pedidos de reparto a workers. Cada pedido en cola en un worker lo demora "
    "aproximadamente 1 segundo y cada km de distancia 0.1 segundos. Elige el worker con el que el "
    "pedido termine antes; en los de prioridad alta evita sobre todo los workers cargados. "
    'Responde solo un JSON: {"worker": "<id>", "razon": "<breve>"}'
)


def por_reglas(pedido, workers):
    """Regla fija: el worker mas cercano, sin mirar la carga."""
    elegido = min(workers, key=lambda w: (w["distancia"], w["id"]))
    return elegido["id"], "el mas cercano"


def por_costo(pedido, workers):
    """Regla fija que combina carga y distancia. Tambien es el respaldo de la IA."""
    elegido = min(workers, key=lambda w: (w["carga"] + 0.1 * w["distancia"], w["id"]))
    return elegido["id"], "menor costo carga + distancia"


def consultar_modelo(pedido, workers):
    datos = {"pedido": {k: pedido[k] for k in ("id", "prioridad", "items")}, "workers": workers}
    cuerpo = {
        "model": MODELO,
        "stream": False,
        "messages": [
            {"role": "system", "content": INSTRUCCIONES},
            {"role": "user", "content": json.dumps(datos, ensure_ascii=False)},
        ],
    }
    openai = URL.rstrip("/").endswith("/completions")
    if not openai:
        cuerpo |= {"format": "json", "options": {"temperature": 0}}
    cabeceras = {"Content-Type": "application/json"}
    if API_KEY:
        cabeceras["Authorization"] = f"Bearer {API_KEY}"
    peticion = urllib.request.Request(URL, json.dumps(cuerpo).encode("utf-8"), cabeceras)
    with urllib.request.urlopen(peticion, timeout=TIMEOUT) as r:
        respuesta = json.load(r)
    mensaje = respuesta["choices"][0]["message"] if openai else respuesta["message"]
    texto = mensaje["content"]
    return json.loads(texto[texto.index("{"): texto.rindex("}") + 1])


def por_ia(pedido, workers):
    try:
        decision = consultar_modelo(pedido, workers)
        if decision.get("worker") not in {w["id"] for w in workers}:
            raise ValueError(f"worker inexistente: {decision.get('worker')}")
        return decision["worker"], "IA: " + str(decision.get("razon", ""))
    except Exception as e:  # el modelo puede no estar, tardar o responder cualquier cosa
        id_, _ = por_costo(pedido, workers)
        return id_, f"RESPALDO por regla, la IA fallo ({type(e).__name__}: {e})"


ESTRATEGIAS = {"ia": por_ia, "cercania": por_reglas, "costo": por_costo}
