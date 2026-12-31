"""Local-only web interface for the Hon reconciliation engine."""
import json
from dataclasses import asdict
from decimal import Decimal, DecimalException
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Flask, abort, jsonify, request
from werkzeug.exceptions import HTTPException

from audit import comparar
from market import history, QuoteError
from nvidia import Nvidia
from parsers.pdf_parser import campos_unicos
from pipeline import ingestar

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "ejemplos"
app = Flask(__name__, static_folder="web", static_url_path="/assets")
app.config.update(MAX_CONTENT_LENGTH=8 * 1024 * 1024, MAX_FORM_PARTS=6,
                  TRUSTED_HOSTS=["localhost", "127.0.0.1"])


@app.after_request
def private(response):
    response.headers.update({"Cache-Control": "no-store", "X-Frame-Options": "DENY",
                             "X-Content-Type-Options": "nosniff",
                             "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; base-uri 'none'; form-action 'self'"})
    return response


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/examples/<path:name>")
def sample(name):
    from flask import send_from_directory
    if name not in {"a.csv", "b.csv", "mercado.json"}:
        abort(404)
    return send_from_directory(EXAMPLES, name, as_attachment=True)


def report(paths, names, llm=None):
    market = json.loads(paths[2].read_text(encoding="utf-8-sig"), parse_float=Decimal,
                        object_pairs_hook=campos_unicos)
    records = []
    for path, name in zip(paths[:2], names):
        record = ingestar(path, name, llm, registrar=False)
        if record.cuarentena:
            first = record.cuarentena[0]
            row = first["tx"].id_origen if first["tx"] else ""
            raise ValueError(f"{name} {row} · {first['motivo']}")
        records.append(record)
    if sum(len(r.aceptadas) for r in records) > 2000 or len(market["cierres"]) > 3000:
        raise ValueError("Máximo 2000 movimientos combinados y 3000 fechas de cierre.")
    series = [{}, {}]
    a, b, changes = comparar(*records, market, series=series)
    return dict(start=market["inicio"], end=market["fin"], currency=market["moneda"],
                names=names, returns=[a, b], gap=b-a,
                records=[[asdict(t) for t in r.aceptadas] for r in records],
                points=[[day.isoformat(), series[0][day], series[1][day]]
                        for day in sorted(series[0].keys() & series[1].keys())],
                changes=[dict(day=d.isoformat(), symbol=s, a=list(map(asdict, left)),
                              b=list(map(asdict, right)), impact=impact)
                         for (d, s), left, right, impact in changes])


def demo(case):
    folder = EXAMPLES / "enero" if case == "month" else EXAMPLES
    names = {"month": ["broker.csv", "registro.csv"], "fee": ["a.csv", "b.csv"],
             "same": ["a.csv", "a.csv"]}[case]
    return report([folder / n for n in names + ["mercado.json"]], names)


def encode(data):
    return app.response_class(json.dumps(data, default=str), mimetype="application/json")


@app.get("/api/demo/<case>")
def example(case):
    if case not in {"month", "fee", "same"}:
        abort(404)
    return encode(demo(case))


@app.before_request
def local_requests():
    if request.method != "POST":
        return
    if request.headers.get("X-Hon") != "local" or request.origin not in (None, request.host_url.rstrip("/")):
        abort(403)


@app.post("/api/market")
def market():
    try:
        return encode(history(request.form.get("symbol", ""), request.form.get("period", "1mo")))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except QuoteError as exc:
        return jsonify(error=str(exc)), 502


@app.post("/api/audit")
def audit():
    with TemporaryDirectory() as directory:
        paths, names = [], []
        for key in ("a", "b", "market"):
            file = request.files[key]
            name = Path(file.filename or "").name
            ext = Path(name).suffix.lower()
            if ext not in ((".json",) if key == "market" else (".csv", ".xlsx", ".xls", ".pdf")):
                return jsonify(error="Formato inválido / Unsupported format"), 400
            if ext == ".pdf" and request.form.get("consent") != "yes":
                return jsonify(error="Se requiere autorización para enviar el PDF a NVIDIA."), 400
            path = Path(directory) / (key + ext)
            file.save(path)
            paths.append(path)
            names.append(name)
        try:
            result = report(paths, names[:2], Nvidia())
        except HTTPException:
            raise
        except (ValueError, DecimalException, KeyError) as exc:
            return jsonify(error=str(exc)[:250]), 400
        except TimeoutError:
            return jsonify(error="Tiempo de espera agotado / Request timed out"), 504
        except Exception:
            return jsonify(error="Revisa los archivos y la conexión / Check files and connection"), 400
        return encode(result)


if __name__ == "__main__":
    from waitress import serve
    print("Hon 2.0   http://127.0.0.1:8765", flush=True)
    serve(app, host="127.0.0.1", port=8765)
