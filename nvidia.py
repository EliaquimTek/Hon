import json
import os
from urllib.request import Request, urlopen


class Nvidia:
    def invoke(self, prompt):
        clave = os.getenv("NVIDIA_API_KEY")
        if not clave:
            raise ValueError("Falta NVIDIA_API_KEY")
        datos = {
            "model": os.getenv("HON_MODEL", "nvidia/nemotron-3-super-120b-a12b"),
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0, "max_tokens": 8192, "stream": False,
        }
        solicitud = Request(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            data=json.dumps(datos).encode(),
            headers={"Authorization": f"Bearer {clave}", "Content-Type": "application/json"})
        with urlopen(solicitud, timeout=120) as respuesta:
            try:
                opcion = json.load(respuesta)["choices"][0]
                if opcion["finish_reason"] != "stop":
                    raise ValueError("Respuesta truncada")
                return opcion["message"]["content"]
            except (KeyError, TypeError, ValueError, IndexError) as exc:
                raise ValueError("Respuesta de NVIDIA inválida o incompleta") from exc
