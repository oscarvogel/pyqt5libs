"""Exportación de datos tabulares sin depender de una ventana Qt."""

import csv
from collections.abc import Mapping

import xlsxwriter

__all__ = ["export_csv", "export_xlsx"]


def _table(rows, headers):
    rows = list(rows)
    if headers is None:
        if not all(isinstance(row, Mapping) for row in rows):
            raise ValueError("Las filas sin claves necesitan encabezados")
        headers = dict.fromkeys(key for row in rows for key in row)

    columns = list(headers)
    values = [columns] if columns else []
    for row in rows:
        if isinstance(row, Mapping):
            row = [row.get(key) for key in columns]
        if len(row) != len(columns):
            raise ValueError("La cantidad de valores no coincide con los encabezados")
        values.append(row)
    return values


def export_csv(path, rows, *, headers=None):
    """Guarda diccionarios o filas con encabezados en un CSV UTF-8."""
    table = _table(rows, headers)
    with open(path, "w", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerows(table)


def export_xlsx(path, rows, *, headers=None):
    """Guarda una hoja XLSX sin interpretar el texto como fórmulas o enlaces."""
    table = _table(rows, headers)
    options = {"strings_to_formulas": False, "strings_to_urls": False}
    with xlsxwriter.Workbook(path, options) as workbook:
        sheet = workbook.add_worksheet()
        for index, row in enumerate(table):
            if sheet.write_row(index, 0, row) != 0:
                raise ValueError(f"La fila {index + 1} supera los límites de Excel")
