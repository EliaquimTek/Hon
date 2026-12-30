from decimal import Decimal
from collections import defaultdict

TOL = Decimal("0.01")

def validar(transacciones, saldo, fuente):
    aceptadas, rechazos = [],[]

    #R1: cantidad x precio = importe

    for t in transacciones:
        if t.tipo in ("compra", "venta") and t.precio is not None:
            if abs(t.cantidad * t.precio - t.importe) > TOL:
                rechazos.append({"tx": t, "motivo": "R1: importe no cuadra"})
                continue
            aceptadas.append(t)


    # R2: efectivo cuadra (bloqueante total)
    pos = defaultdict(Decimal, saldo.posicion_inicial)
    for t in aceptadas:
        if t.tipo == "compra": pos[t.instrumento] += t.cantidad
        elif t.tipo == "venta": pos[t.instrumento] -= t.cantidad
        elif t.tipo == "split": pos[t.instrumento] *= t.cantidad

    for instr, q in saldo.posicion_final.items():
        if pos[instr] != q:
            rechazos.append({"tx": None, "motivo": f"R2: {instr} {pos[instr]}≠{q}"})
            return[], rechazos


    #R3: efectivo cuadra (bloqueante total)
    cash = saldo.efectivo_inicial

    for t in aceptadas:
        if t.tipo == "compra": cash -= t.importe + t.comision
        elif t.tipo == "venta": cash += t.importe - t.comision
        elif t.tipo == "dividendo": cash += t.importe
        elif t.tipo == "deposito":  cash += t.importe
        elif t.tipo == "retiro": cash -= t.importe


        if abs(cash - saldo.effectivo_final) > TOL:
            rechazos.append({"tx": None, "motivo": f"R3: efectivo {cash}≠{saldo.efectivo_final}"})
            return[], rechazos
        return aceptadas, rechazos