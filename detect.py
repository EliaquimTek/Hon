from pathlib import Path

def detecta_formato(path: Path) -> str:

    ext = path.suffix.lower()
    if ext == ".cvs": return "cvs"
    if ext in (".xlsx", ".xls"): return "excel"
    if ext == ".pdf": return "pfd"
    raise ValueError(f"Formato no soportado:{ext}")