import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class Nvidia:
    def invoke(self, prompt):
        clave = os.getenv("NVIDIA_API_KEY")
        if not clave:
            raise ValueError("Falta NVIDIA_API_KEY")
        datos = {
            "model": os.getenv("HON_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0, "max_tokens": 8192, "stream": False,
        }
        solicitud = Request(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            data=json.dumps(datos).encode(),
            headers={"Authorization": f"Bearer {clave}", "Content-Type": "application/json"})
        try:
            conexion = urlopen(solicitud, timeout=120)
        except HTTPError as exc:
            if exc.code != 410:
                raise
            exc.close()
            raise ValueError(
                f"HTTP 410: NVIDIA ya no ofrece el recurso solicitado para {datos['model']}. "
                "Revisa https://integrate.api.nvidia.com/v1/models y cambia HON_MODEL."
            ) from exc
        with conexion as respuesta:
            try:
                opcion = json.load(respuesta)["choices"][0]
                if opcion["finish_reason"] != "stop":
                    raise ValueError("Respuesta truncada")
                return opcion["message"]["content"]
            except (KeyError, TypeError, ValueError, IndexError) as exc:
                raise ValueError("Respuesta de NVIDIA inválida o incompleta") from exc
