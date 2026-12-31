import argparse
import csv
import json
import sys
from decimal import Decimal, DecimalException
from pathlib import Path
from zipfile import BadZipFile

from audit import comparar, detalle
from nvidia import Nvidia
from pipeline import ingestar


def main():
    parser = argparse.ArgumentParser(description="Valida un registro o compara dos carteras.")
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path, nargs="?")
    parser.add_argument("--mercado", type=Path, help="JSON con capital y precios")
    parser.add_argument("--nvidia", action="store_true", help="Envía el texto del PDF a NVIDIA")
    args = parser.parse_args()
    if bool(args.b) != bool(args.mercado):
        parser.error("Para comparar indica el segundo archivo y --mercado")
    llm = Nvidia() if args.nvidia else None

    def leer(path):
        if llm and path.suffix.lower() == ".pdf":
            print(f"Leyendo {path.name} con NVIDIA. La respuesta puede tardar varios minutos.",
                  file=sys.stderr, flush=True)
        resultado = ingestar(path, str(path), llm)
        print(f"{path} | Aceptadas: {len(resultado.aceptadas)} | Rechazos: {len(resultado.cuarentena)}")
        for r in resultado.cuarentena:
            print(" -", r["motivo"], detalle(r["tx"]) if r["tx"] else "")
        if resultado.saldo:
            saldo = resultado.saldo
            print(f"Periodo {saldo.fecha_inicio} a {saldo.fecha_fin} | "
                  f"Efectivo inicial: {saldo.efectivo_inicial} {saldo.moneda} | "
                  f"Efectivo final: {saldo.efectivo_final} {saldo.moneda}")
            for nombre, posiciones in (("iniciales", saldo.posicion_inicial),
                                       ("finales", saldo.posicion_final)):
                valores = ", ".join(f"{n} {simbolo}" for simbolo, n in posiciones.items())
                print(f"Posiciones {nombre}: {valores or 'ninguna'}")
            for t in resultado.aceptadas:
                print(detalle(t), t.fecha)
        return resultado

    try:
        a = leer(args.a)
        if not args.b:
            return int(bool(a.cuarentena))
        b = leer(args.b)
        mercado = json.loads(args.mercado.read_text(encoding="utf-8-sig"), parse_float=Decimal)
        ta, tb, cambios = comparar(a, b, mercado)
        for (dia, simbolo), antes, despues, impacto in cambios:
            print(f"{dia} {simbolo or 'Efectivo'} | impacto {impacto:+.6f} puntos porcentuales")
            for etiqueta, grupo in (("A", antes), ("B", despues)):
                print(etiqueta, " | ".join(map(detalle, grupo)) or "sin movimiento")
        print(f"TWR A: {ta:.6f}% | TWR B: {tb:.6f}% | B - A: {tb-ta:+.6f} puntos porcentuales")
        return 0
    except TimeoutError:
        parser.exit(2, "Error: se agotó el tiempo de espera. Vuelve a intentarlo o usa CSV.\n")
    except (ValueError, OSError, KeyError, TypeError, AttributeError, DecimalException,
            csv.Error, BadZipFile, ImportError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
