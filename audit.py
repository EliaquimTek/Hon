from collections import defaultdict
from decimal import Decimal

from parsers.csv_parser import campo, fecha, numero
from parsers.pdf_parser import posiciones
from validate import aplicar


def agrupar(registro):
    grupos = defaultdict(list)
    for t in registro.aceptadas:
        grupos[t.fecha, t.instrumento].append(t)
    return grupos


def detalle(t):
    return (f"{t.tipo} cantidad={t.cantidad} precio={t.precio} importe={t.importe} "
            f"{t.moneda} comisión={t.comision} [{t.fuente} {t.id_origen}]")


def firma(grupo):
    movimientos = [(t.tipo, t.cantidad, t.precio, t.importe, t.comision) for t in grupo]
    if any(t.tipo == "split" for t in grupo):
        return movimientos
    return sorted(movimientos, key=lambda m: (m[0], m[1], m[2] or 0, m[3], m[4]))


def comparar(a, b, mercado, *, series=None):
    inicio, fin = fecha(mercado["inicio"]), fecha(mercado["fin"])
    moneda = campo(mercado, "moneda")
    efectivo = numero(mercado["efectivo_inicial"])
    inicial = posiciones(mercado["posicion_inicial"])
    precios = {fecha(d): posiciones(p) for d, p in mercado["cierres"].items()}
    if inicio > fin:
        raise ValueError("Periodo invertido")
    cortes = {fin}
    for registro in (a, b):
        if registro.cuarentena:
            raise ValueError("Hay rechazos. Corrígelos antes de comparar.")
        s = registro.saldo
        if s and (s.fecha_inicio, s.fecha_fin, s.moneda, s.efectivo_inicial, s.posicion_inicial) != (
                inicio, fin, moneda, efectivo, inicial):
            raise ValueError("El saldo inicial, periodo o moneda no coincide con el escenario")
        for t in registro.aceptadas:
            if t.moneda != moneda or not inicio <= t.fecha <= fin:
                raise ValueError(f"Moneda o fecha incompatible en {detalle(t)}")
            if t.tipo in ("deposito", "retiro"):
                cortes.add(t.fecha)

    def valor(caja, pos, dia, cotizaciones):
        total = caja
        for simbolo, unidades in pos.items():
            if unidades:
                precio = cotizaciones.get(simbolo)
                if precio is None or precio <= 0:
                    raise ValueError(f"Falta precio positivo para {simbolo} el {dia}")
                total += unidades * precio
        return total

    def twr(grupos, curva=None):
        caja = efectivo
        pos = defaultdict(Decimal, inicial)
        base = valor(caja, pos, inicio, posiciones(mercado.get("apertura", {})))
        factor = Decimal(1)
        dias = defaultdict(list)
        for (dia, _), grupo in grupos.items():
            dias[dia].extend(grupo)
        fechas = cortes | dias.keys()
        if curva is not None:
            fechas.update(d for d in precios if inicio <= d <= fin)
        for dia in sorted(fechas):
            flujo = Decimal(0)
            for t in dias[dia]:
                cambio = aplicar(t, pos)
                caja += cambio
                if t.tipo in ("deposito", "retiro"):
                    flujo += cambio
            if curva is not None and dia not in cortes and dia in precios:
                # Optional observations never introduce extra compounding periods.
                if base > 0 and all(not q or precios[dia].get(k, 0) > 0 for k, q in pos.items()):
                    curva[dia] = (factor * (valor(caja, pos, dia, precios[dia]) / base) - 1) * 100
            if dia in cortes:
                if base <= 0:
                    raise ValueError("Se requiere capital positivo al iniciar cada tramo")
                cierre = valor(caja, pos, dia, precios.get(dia, {}))
                factor *= (cierre - flujo) / base
                base = cierre
                if curva is not None:
                    curva[dia] = (factor - 1) * 100
        return (factor - 1) * 100

    actual, objetivo = agrupar(a), agrupar(b)
    tasa_a = anterior = twr(actual, series[0] if series is not None else None)
    diferencias = []
    for clave in sorted(actual.keys() | objetivo.keys()):
        antes, despues = actual[clave], objetivo[clave]
        if firma(antes) == firma(despues):
            continue
        actual[clave] = despues
        nueva = twr(actual)
        diferencias.append((clave, antes, despues, nueva - anterior))
        anterior = nueva
    return tasa_a, twr(objetivo, series[1] if series is not None else None), diferencias
