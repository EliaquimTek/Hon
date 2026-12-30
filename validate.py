from collections import defaultdict
from decimal import Decimal

TOL = Decimal("0.01")


def error_fila(t):
    if t.tipo not in ("compra", "venta", "dividendo", "comision", "deposito", "retiro", "split"):
        return "tipo desconocido"
    if min(t.importe, t.comision, t.cantidad) < 0:
        return "se requieren magnitudes positivas o cero"
    if t.tipo in ("compra", "venta"):
        if t.precio is None or t.precio <= 0 or t.cantidad <= 0:
            return "faltan precio o cantidad positivos"
        if abs(t.cantidad * t.precio - t.importe) > TOL:
            return "importe no cuadra"
    elif t.comision:
        return "comisión adicional solo permitida en compra o venta"
    elif t.tipo == "split" and (t.cantidad <= 0 or t.importe):
        return "factor de split o importe inválido"


def validar_sin_saldo(transacciones):
    aceptadas, rechazos = [], []
    for t in transacciones:
        motivo = error_fila(t)
        if motivo:
            rechazos.append({"tx": t, "motivo": f"R1: {motivo}"})
        else:
            aceptadas.append(t)
    return aceptadas, rechazos


def aplicar(t, pos):
    if t.tipo == "compra":
        pos[t.instrumento] += t.cantidad
        return -t.importe - t.comision
    if t.tipo == "venta":
        pos[t.instrumento] -= t.cantidad
        return t.importe - t.comision
    if t.tipo == "split":
        pos[t.instrumento] *= t.cantidad
        return Decimal(0)
    return -t.importe if t.tipo in ("retiro", "comision") else t.importe


def validar(transacciones, saldo, fuente):
    aceptadas, rechazos = validar_sin_saldo(transacciones)
    pos = defaultdict(Decimal, saldo.posicion_inicial)
    cash = saldo.efectivo_inicial
    if saldo.fecha_inicio > saldo.fecha_fin:
        rechazos.append({"tx": None, "motivo": "Periodo inválido"})
    for t in sorted(aceptadas, key=lambda t: t.fecha):
        if t.moneda != saldo.moneda or not saldo.fecha_inicio <= t.fecha <= saldo.fecha_fin:
            rechazos.append({"tx": t, "motivo": "Moneda o fecha fuera del extracto"})
        cash += aplicar(t, pos)
    for instr in sorted(pos.keys() | saldo.posicion_final.keys()):
        final = saldo.posicion_final.get(instr, 0)
        if pos[instr] != final:
            rechazos.append({"tx": None, "motivo": f"R2: {instr} {pos[instr]} != {final}"})
    if abs(cash - saldo.efectivo_final) > TOL:
        rechazos.append({"tx": None, "motivo": f"R3: efectivo {cash} != {saldo.efectivo_final}"})
    return ([] if rechazos else aceptadas), rechazos
