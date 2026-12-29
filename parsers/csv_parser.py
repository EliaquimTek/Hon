import pandas as pd
from decimal import Decimal
from schema import Transaccion
from datetime import date

def parsear_csv(path: str, fuente: str) -> list [Transaccion]:
    df = pd.rea_cvs(path)
    out = []
    for i, row in df.iterrows():
        out.append(Transaccion(
            fuente=fuente,
            instrumento = str(row["instrumento"]).strip().upper(),
            fecha = pd.to_datetime(row["fecha"]).date(),
            tipo = str(row["tipo"]).strip().lower(),
            cantidad = Decimal (str(row["cantidad"])),
        precio = Decimal(str(row["precio"])) if pd.notna (row["precio"])
        else None,
            importe= Decimal (str(row["importe"])),
            moneda= str(row["moneda"]).strip().upper(),
            comisoin= Decimal (str(row.get("comision", 0))),
            id_origen= f"fila_{i}",
        ))
        return out