from pathlib import Path

from detect import detectar_formato
from parsers.csv_parser import parsear_csv
from parsers.excel_parser import parsear_excel
from parsers.pdf_parser import extraer_pdf_con_ia
from validate import validar, validar_sin_saldo
from quarantine import registrar_cuarentena
from schema import ResultadoIngesta


def ingestar(path: Path, fuente: str, llm=None, *, registrar=True) -> ResultadoIngesta:
    fmt = detectar_formato(path)
    rechazos = []
    saldo = None
    if fmt == "pdf":
        tx, saldo = extraer_pdf_con_ia(path, fuente, llm)
        aceptadas, rechazos = validar(tx, saldo, fuente)
    else:
        parser = parsear_csv if fmt == "csv" else parsear_excel
        tx = parser(path, fuente, rechazos)
        aceptadas, errores = validar_sin_saldo(tx)
        rechazos.extend(errores)
    if registrar:
        registrar_cuarentena(fuente, rechazos)
    return ResultadoIngesta(aceptadas, rechazos, saldo)
