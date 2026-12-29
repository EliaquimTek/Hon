from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional, Literal

@dataclass
class Transaccion:
    fuente: str 
    strinstrumento: str
    fecha: date
    tipo: Literal["compra","venta","dividiendo","split","comision","deposito",
    "retiro"]
    cantidad: Decimal
    precio: Optional[Decimal]
    importe: Decimal
    moneda: str
    comision: Decimal = Decimal("0")
    id_origen: Optional[str] = None

@dataclass
class SaldoDeclarado:
    fuente: str
    fecha_inicio: date
    fecha_fin: date
    posicion_inicial:dict[str,Decimal]
    posicion_final: dict[str, Decimal]    
    efectivo_inicial: Decimal
    efectivo_final: Decimal
    moneda: str

@dataclass
class ResultadoIngesta:
    aceptadas: list[Transaccion]
    cuarentena: list[dict]
    saldo: Optional[SaldoDeclarado]
    