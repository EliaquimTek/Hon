import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from schema import Transaccion


def numero(valor):
    try:
        n = Decimal(str(valor))
    except InvalidOperation:
        raise ValueError(f"Número inválido: {valor}") from None
    if not n.is_finite():
        raise ValueError("Número no finito")
    return n


def fecha(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    return date.fromisoformat(str(valor))


def campo(row, clave):
    valor = row[clave]
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"Falta {clave}")
    return valor.strip().upper()


def transaccion(row, fuente, origen):
    precio = row["precio"]
    tipo = campo(row, "tipo").lower()
    instrumento = "" if tipo in ("deposito", "retiro", "comision") and not row.get("instrumento") else campo(row, "instrumento")
    return Transaccion(
        fuente=fuente, instrumento=instrumento, fecha=fecha(row["fecha"]),
        tipo=tipo, cantidad=numero(row["cantidad"]),
        precio=None if precio in (None, "") else numero(precio),
        importe=numero(row["importe"]), moneda=campo(row, "moneda"),
        comision=numero(0 if row.get("comision") in (None, "") else row["comision"]),
        id_origen=origen,
    )


def leer_filas(filas, fuente, rechazos=None):
    encabezado = [str(c).strip().lower() for c in next(filas, ())]
    requeridas = {"instrumento", "fecha", "tipo", "cantidad", "precio", "importe", "moneda"}
    if not requeridas.issubset(encabezado) or len(set(encabezado)) != len(encabezado):
        raise ValueError(f"{fuente}: columnas repetidas o faltantes {sorted(requeridas - set(encabezado))}")
    out = []
    for i, valores in enumerate(filas, 2):
        if all(v in (None, "") for v in valores):
            continue
        try:
            row = dict(zip(encabezado, valores, strict=True))
            out.append(transaccion(row, fuente, f"fila_{i}"))
        except (ValueError, KeyError, TypeError) as exc:
            if rechazos is None:
                raise ValueError(f"Fila {i}: {exc}") from exc
            rechazos.append({"tx": None, "motivo": f"Fila {i}: {exc}", "fila": valores})
    return out


def parsear_csv(path, fuente, rechazos=None):
    with open(path, encoding="utf-8-sig", newline="") as archivo:
        return leer_filas(csv.reader(archivo, strict=True), fuente, rechazos)
