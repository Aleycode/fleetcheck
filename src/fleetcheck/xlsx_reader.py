"""Read and write Excel workbooks with openpyxl.

The Portal exports the fault list as an .xlsx workbook. Rows are produced one
at a time by a generator and the workbook is opened read-only, so the whole
sheet is never held in memory.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable, Iterator

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font


def _text(value: object) -> str:
    """A cell as the text a person sees: 478598.0 is '478598', an empty cell is ''."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def read_rows(path: str | Path) -> Iterator[dict[str, str]]:
    """Yield every data row of the first sheet as a {column header: value} dictionary."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook.worksheets[0].iter_rows(values_only=True)
        header = [_text(cell) for cell in next(rows, ())]
        for row in rows:
            values = [_text(cell) for cell in row]
            if any(values):
                yield {name: value for name, value in zip(header, values) if name}
    finally:
        workbook.close()


def write_sheet(path: str | Path, header: list[str], rows: Iterable[Iterable[object]], title: str = "Sheet1") -> None:
    """Write one sheet with a bold, frozen header row."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title
    sheet.append(header)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    sheet.freeze_panes = "A2"
    for row in rows:
        sheet.append(list(row))
    for column, name in zip(sheet.columns, header):
        longest = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[column[0].column_letter].width = min(max(longest, len(name)) + 2, 80)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
