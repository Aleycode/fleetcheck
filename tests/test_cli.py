from fleetcheck.cli import main
from fleetcheck.xlsx_reader import read_rows, write_sheet


def write_xlsx(path, rows):
    write_sheet(path, rows[0], rows[1:])


HEADER = ["No", "Plaka", "KM", "Açıklama", "Arıza Tarihi", "Son Durum", "Marka"]


def test_run_writes_graph_report_and_review_queue(tmp_path):
    export = tmp_path / "export.xlsx"
    write_xlsx(export, [HEADER,
                        ["1", "34 TEST 01", "1000", "LASTİK PATLAK", "01.09.2026 10:00", "Görev Tamamlandı", "FORD"],
                        ["2", "34 TEST 01", "900", "genel kontrol", "02.09.2026 10:00", "Görev Tamamlandı", "FORD"]])
    out = tmp_path / "out"
    assert main(["run", str(export), "--out", str(out), "--salt", str(tmp_path / "salt")]) == 0
    assert "TEST" not in (out / "graph.ttl").read_text(encoding="utf-8")
    assert "Mileage runs backwards" in (out / "report.md").read_text(encoding="utf-8")
    assert [row["wording"] for row in read_rows(out / "review_queue.xlsx")] == ["genel kontrol"]


def test_numbers_typed_as_numbers_are_read_like_text(tmp_path):
    export = tmp_path / "export.xlsx"
    write_xlsx(export, [HEADER, [7, "34 TEST 01", 478598, "LASTİK PATLAK", "01.09.2026 10:00", "Görev Tamamlandı", "FORD"]])
    row = next(read_rows(export))
    assert row["No"] == "7" and row["KM"] == "478598"


def test_run_stops_when_a_column_is_missing(tmp_path, caplog):
    export = tmp_path / "export.xlsx"
    write_xlsx(export, [["No", "Plaka", "KM"], ["1", "34 TEST 01", "1000"]])
    out = tmp_path / "out"
    assert main(["run", str(export), "--out", str(out), "--salt", str(tmp_path / "salt")]) == 2
    assert "Açıklama" in caplog.text and not out.exists()
