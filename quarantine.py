import json
from datetime import datetime

def registrar_cuarentena(fuente, rechazos, ruta="cuarentena/cuarentena.jsonl"):
    with open(ruta, "a") as f:
        for r in rechazos:
            f.write(json.dumps({
                "timestamp": datetime.utcnow().isoformat(),
                "fuente": fuente,
                "motivo": r["motivo"],
                "transaccion": r["tx"].__dict__ if r["tx"] else None,
            }, default=str) + "\n")