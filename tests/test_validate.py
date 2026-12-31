import csv
import json
import tempfile
import unittest
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import Mock, patch

from audit import comparar
from pipeline import ingestar
from quarantine import registrar_cuarentena
from schema import ResultadoIngesta, SaldoDeclarado
from validate import validar, validar_sin_saldo

BASE = Path(__file__).resolve().parents[1] / "ejemplos"


class Hon(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.a = ingestar(BASE / "a.csv", "a")
        self.b = ingestar(BASE / "b.csv", "b")
        self.m = json.loads((BASE / "mercado.json").read_text())
        self.t = self.a.aceptadas[0]
        self.s = SaldoDeclarado("a", date(2025, 1, 1), date(2025, 1, 4),
                                {}, {"NVDA": D(2)}, D(1000), D(899), "USD")

    def test_csv(self):
        self.assertEqual(len(self.a.aceptadas), 2)
        self.assertEqual(self.t.id_origen, "fila_2")
        self.assertEqual(self.t.comision, D(1))

    def test_rechazos(self):
        path = self.dir / "mal.CSV"
        path.write_text((BASE / "a.csv").read_text() +
                        "2025-01-01,X,venta,1,10,NaN,USD,0\n2025-01-01,Y,compra,1,10,12,USD,0\n")
        log = self.dir / "privado" / "rechazos.jsonl"
        with patch("pipeline.registrar_cuarentena", side_effect=lambda f, r: registrar_cuarentena(f, r, log)):
            resultado = ingestar(path, "mal")
        filas = [json.loads(line) for line in log.read_text(encoding="utf8").splitlines()]
        self.assertEqual(len(filas), 2)
        self.assertEqual(filas[1]["transaccion"]["id_origen"], "fila_5")
        self.assertEqual(len(resultado.aceptadas), 2)
        with self.assertRaisesRegex(ValueError, "rechazos"):
            comparar(resultado, self.b, self.m)

    def test_r1(self):
        for kw in (dict(precio=None), dict(tipo="otro"), dict(comision=D(-1)), dict(importe=D("200.02"))):
            self.assertFalse(validar_sin_saldo([replace(self.t, **kw)])[0])
        self.assertTrue(validar_sin_saldo([replace(self.t, importe=D("200.01"))])[0])

    def test_saldos(self):
        self.assertEqual(validar(self.a.aceptadas, self.s, "a"), (self.a.aceptadas, []))
        for kw in (dict(posicion_final={}), dict(efectivo_final=D(900)), dict(moneda="MXN"),
                   dict(fecha_inicio=date(2025, 1, 3))):
            self.assertFalse(validar(self.a.aceptadas, replace(self.s, **kw), "a")[0])
        self.assertEqual(len(validar([], self.s, "a")[1]), 2)

    def test_movimientos(self):
        tx = [self.t]
        for tipo, cantidad, importe in [("split", 2, 0), ("venta", 2, 200), ("dividendo", 0, 10),
                                       ("comision", 0, 1), ("retiro", 0, 109)]:
            tx.append(replace(self.t, tipo=tipo, cantidad=D(cantidad), importe=D(importe), comision=D(0)))
        self.assertEqual(validar(tx, self.s, "a"), (tx, []))

    def test_twr(self):
        a, b, cambios = comparar(self.a, self.b, self.m)
        self.assertEqual(a, (D("1.019") * (D(1129) / 1119) - 1) * 100)
        self.assertEqual(b, (D("1.020") * (D(1130) / 1120) - 1) * 100)
        self.assertEqual(len(cambios), 1)
        self.assertEqual(cambios[0][-1], b-a)

    def test_duplicados_y_atribucion(self):
        self.b.aceptadas.append(self.b.aceptadas[0])
        self.b.aceptadas.pop(1)
        a, b, cambios = comparar(self.a, self.b, self.m)
        self.assertEqual(len(cambios), 2)
        self.assertAlmostEqual(sum(c[-1] for c in cambios), b-a)
        self.assertEqual(comparar(self.b, self.b, self.m)[2], [])

    def test_apertura(self):
        vacio = ResultadoIngesta([], [], None)
        self.m.update(posicion_inicial={"NVDA": 1}, apertura={"NVDA": 100}, efectivo_inicial=0)
        self.assertEqual(comparar(vacio, vacio, self.m)[0], 15)

    def test_datos_insuficientes(self):
        for kw in (dict(cierres={}), dict(moneda="MXN"), dict(efectivo_inicial=0), dict(fin="2025-01-02")):
            with self.assertRaises(ValueError):
                comparar(self.a, self.b, self.m | kw)

    def test_sin_llm(self):
        with self.assertRaisesRegex(ValueError, "PDF requiere"):
            ingestar(self.dir / "a.pdf", "a")
        with self.assertRaisesRegex(ValueError, "Formato"):
            ingestar(self.dir / "a.txt", "a")

    def test_excel(self):
        import openpyxl
        import xlwt
        filas = list(csv.reader((BASE / "a.csv").read_text().splitlines()))
        libro = openpyxl.Workbook()
        antiguo = xlwt.Workbook()
        hoja = antiguo.add_sheet("datos")
        for i, fila in enumerate(filas):
            libro.active.append(fila)
            for j, valor in enumerate(fila):
                hoja.write(i, j, valor)
        libro.save(self.dir / "a.xlsx")
        antiguo.save(str(self.dir / "a.xls"))
        for ext in ("xls", "xlsx"):
            self.assertEqual(ingestar(self.dir / f"a.{ext}", "a"), self.a)

    def test_pdf_simulado(self):
        from reportlab.pdfgen.canvas import Canvas
        path = self.dir / "a.pdf"
        pdf = Canvas(str(path))
        pdf.drawString(50, 700, "Prueba NVDA")
        pdf.save()
        datos = {"transacciones": [dict(vars(t), pagina=1) for t in self.a.aceptadas],
                 "saldo": vars(self.s)}
        doble = Mock()
        doble.invoke.return_value = json.dumps(datos, default=str)
        resultado = ingestar(path, "a", doble)
        self.assertIn("Prueba NVDA", doble.invoke.call_args.args[0])
        self.assertEqual(resultado.saldo, self.s)
        self.assertEqual(len(resultado.aceptadas), 2)
        from io import StringIO
        from main import main
        import sys
        args = ["main.py", str(path), str(BASE / "b.csv"), "--mercado",
                str(BASE / "mercado.json"), "--nvidia"]
        with (patch.object(sys, "argv", args), patch("main.Nvidia", return_value=doble),
              patch("sys.stdout", new_callable=StringIO) as salida,
              patch("sys.stderr", new_callable=StringIO) as avisos):
            self.assertEqual(main(), 0)
            self.assertIn("Leyendo a.pdf con NVIDIA", avisos.getvalue())
            self.assertIn("Efectivo final: 899 USD", salida.getvalue())
            self.assertIn("Posiciones finales: 2 NVDA", salida.getvalue())
            self.assertIn("B - A: +0.100080", salida.getvalue())
        valido = doble.invoke.return_value
        for valor in ("mal", "{}", '{"error":"incompleto"}',
                      '{"error":"incompleto",' + valido[1:],
                      '{"transacciones":[],' + valido[1:]):
            doble.invoke.return_value = valor
            with self.assertRaises(ValueError):
                ingestar(path, "a", doble)

    @patch("nvidia.urlopen")
    @patch.dict("os.environ", {"NVIDIA_API_KEY": "ficticia"})
    def test_adaptador_sin_red(self, abrir):
        from nvidia import Nvidia
        flujo = abrir.return_value.__enter__.return_value
        flujo.read.return_value = b'{"choices":[{"finish_reason":"stop","message":{"content":"{}"}}]}'
        self.assertEqual(Nvidia().invoke("prueba"), "{}")
        flujo.read.return_value = b'{"choices":[{"finish_reason":"length"}]}'
        with self.assertRaises(ValueError):
            Nvidia().invoke("prueba")

    @patch("nvidia.urlopen")
    @patch.dict("os.environ", {"NVIDIA_API_KEY": "ficticia", "HON_MODEL": "modelo-antiguo"})
    def test_modelo_retirado(self, abrir):
        from urllib.error import HTTPError
        from nvidia import Nvidia
        abrir.side_effect = HTTPError("https://example.org", 410, "Gone", {}, None)
        with self.assertRaisesRegex(ValueError, "410.*modelo-antiguo.*HON_MODEL"):
            Nvidia().invoke("prueba")
