import json
from datetime import datetime, timezone
from pathlib import Path


def registrar_cuarentena(fuente, rechazos, ruta="libro/cuarentena/cuarentena.jsonl"):
    if not rechazos:
        return
    path = Path(ruta)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as archivo:
        for r in rechazos:
            archivo.write(json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "fuente": fuente, "motivo": r["motivo"],
                "transaccion": vars(r["tx"]) if r["tx"] else r.get("fila"),
            }, default=str, ensure_ascii=False) + "\n")
