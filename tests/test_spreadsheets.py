import csv

import pytest
from openpyxl import load_workbook

from pyqt5libs.spreadsheets import export_csv, export_xlsx


def read_rows(path):
    if path.suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as stream:
            return list(csv.reader(stream))
    book = load_workbook(path)
    try:
        return [list(row) for row in book.active.values]
    finally:
        book.close()


@pytest.mark.parametrize("export,extension", [(export_csv, "csv"), (export_xlsx, "xlsx")])
def test_dictionary_rows_share_columns_in_order_of_appearance(tmp_path, export, extension):
    path = tmp_path / f"personas.{extension}"
    export(path, [{"nombre": "Pérez, Ana"}, {"ciudad": "Córdoba", "nombre": "Luis"}])
    assert read_rows(path) == [
        ["nombre", "ciudad"],
        ["Pérez, Ana", "" if extension == "csv" else None],
        ["Luis", "Córdoba"],
    ]


@pytest.mark.parametrize("export,extension", [(export_csv, "csv"), (export_xlsx, "xlsx")])
def test_empty_data_with_and_without_headers(tmp_path, export, extension):
    path = tmp_path / f"vacio.{extension}"
    export(path, [], headers=["ID", "Nombre"])
    assert read_rows(path) == [["ID", "Nombre"]]
    export(path, [])
    assert read_rows(path) == []


def test_csv_preserves_quoted_text_and_line_breaks(tmp_path):
    path = tmp_path / "datos.csv"
    export_csv(path, [[0, 'Uno, "dos"\ntres']], headers=["ID", "Nota"])
    assert read_rows(path) == [["ID", "Nota"], ["0", 'Uno, "dos"\ntres']]


def test_xlsx_keeps_numbers_and_literal_text(tmp_path):
    path = tmp_path / "datos.xlsx"
    export_xlsx(path, [[0, "=1+2"]], headers=["ID", "Nota"])
    book = load_workbook(path, data_only=True)
    try:
        assert list(book.active.values) == [("ID", "Nota"), (0, "=1+2")]
    finally:
        book.close()


def test_invalid_row_does_not_overwrite_existing_file(tmp_path):
    path = tmp_path / "datos.csv"
    path.write_text("original", encoding="utf-8")
    with pytest.raises(ValueError):
        export_csv(path, [["Ana"]], headers=["ID", "Nombre"])
    assert path.read_text(encoding="utf-8") == "original"
