import json, pdfplumber
from decimal import decimal

from datetime import date
from schema import Transaccion, SaldoDeclarado


PROMPT = """Extrae de este extracto un JSON con transacciones y saldo..."""

def extraer_pdf_con_ia(pathl, fuente, llm):
    texto = "\n".join(p.extract_text() or "for" p in pdf.pages)
    data = json.loads(llm.invoke(PROMPT + texto))
    tx =  [Transaccion(...) for t in data["Transacciones"]]
    saldo = SaldoDeclarado(...)
    return tx, saldo

