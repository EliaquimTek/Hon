from pathlib import Path


def detectar_formato(path: Path) -> str:
    ext = path.suffix.lower()
    formatos = {".csv": "csv", ".xlsx": "excel", ".xls": "excel", ".pdf": "pdf"}
    if ext not in formatos:
        raise ValueError(f"Formato no soportado: {ext}")
    return formatos[ext]
