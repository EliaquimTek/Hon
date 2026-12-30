from pathlib import Path

from parsers.csv_parser import leer_filas


def parsear_excel(path, fuente, rechazos=None):
    if Path(path).suffix.lower() == ".xls":
        import xlrd
        with xlrd.open_workbook(str(path)) as libro:
            hoja = libro.sheet_by_index(0)
            filas = ([xlrd.xldate_as_datetime(c.value, libro.datemode)
                      if c.ctype == xlrd.XL_CELL_DATE else c.value for c in fila]
                     for fila in hoja.get_rows())
            return leer_filas(filas, fuente, rechazos)

    from openpyxl import load_workbook
    libro = load_workbook(path, read_only=True, data_only=True)
    try:
        return leer_filas(libro.worksheets[0].values, fuente, rechazos)
    finally:
        libro.close()
