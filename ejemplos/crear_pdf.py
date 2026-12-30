from pathlib import Path

from reportlab.pdfgen.canvas import Canvas

path = Path(__file__).resolve().parents[1] / "data" / "inbox" / "hon_demo.pdf"
path.parent.mkdir(parents=True, exist_ok=True)
if path.exists():
    raise SystemExit(f"Ya existe {path}")
pdf = Canvas(str(path))
for i, linea in enumerate([
    "Extracto ficticio de prueba - USD - 2025-01-01 a 2025-01-04",
    "Inicio: efectivo 1000 USD, sin posiciones.",
    "2025-01-02 Compra 2 NVDA a 100 USD, importe bruto 200 USD, comision 1 USD.",
    "2025-01-03 Deposito de efectivo 100 USD sin comision.",
    "Final: efectivo 899 USD y 2 acciones NVDA. Pagina 1 de 1.",
]):
    pdf.drawString(40, 750 - i * 26, linea)
pdf.save()
print(path)
