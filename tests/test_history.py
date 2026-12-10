from datetime import datetime, timezone

import pytest
from rdflib.namespace import RDF

from fleetcheck.cli import main
from fleetcheck.graph import DATA, vehicle_code
from fleetcheck.history import ACROSS, build_dataset, period_of
from fleetcheck.provenance import PROV
from fleetcheck.report import history as history_report
from fleetcheck.rules import RULE
from fleetcheck.taxonomy import CONCEPT as C, FLEET
from fleetcheck.xlsx_reader import write_sheet

from conftest import row

SALT = b"test-salt"
HEADER = ["No", "Plaka", "KM", "Marka", "Açıklama", "Arıza Tarihi", "Son Durum"]


def export(tmp_path, name, rows):
    path = tmp_path / name
    write_sheet(path, HEADER, [[r[column] for column in HEADER] for r in rows])
    return path, rows


def brakes(month, plate="A", first_row=1):
    """Brake faults on three days of one month: a chronic fault in that export."""
    texts = ["FREN BALATA İKAZ", "EL FRENİ TUTMUYOR", "ABS İKAZ"]
    return [row(first_row + i, plate, 1000 + 100 * i + 1000 * month, text, f"{3 + 8 * i:02d}.{month:02d}.2026 10:00")
            for i, text in enumerate(texts)]


def two_months(tmp_path, taxonomy, september, october):
    exports = [export(tmp_path, "october.xlsx", october), export(tmp_path, "september.xlsx", september)]
    return build_dataset(exports, taxonomy, SALT, started=datetime(2026, 12, 10, tzinfo=timezone.utc))


def across(dataset, kind):
    graph = dataset.graph(ACROSS)
    return {(str(graph.value(f, FLEET.aboutVehicle)).rsplit("/", 1)[-1], graph.value(f, FLEET.aboutSystem))
            for f in graph.subjects(RDF.type, kind)}


def test_an_export_is_named_after_the_month_most_of_its_rows_fall_in():
    rows = [row(1, "A", 1, "x", "30.09.2026 10:00"), row(2, "A", 2, "x", "29.09.2026 10:00"),
            row(3, "A", 3, "x", "01.10.2026 10:00")]
    assert period_of(rows) == "2026-09"


def test_each_export_is_a_named_graph_whatever_the_order_given(tmp_path, taxonomy):
    dataset, periods, _ = two_months(tmp_path, taxonomy, brakes(9), brakes(10))
    assert [p.name for p in periods] == ["2026-09", "2026-10"]
    september, october = (dataset.graph(p.graph) for p in periods)
    # Both exports have a row 1; they are two records, each in its own graph.
    assert (DATA["record/2026-09/1"], RDF.type, FLEET.FaultRecord) in september
    assert (DATA["record/2026-10/1"], RDF.type, FLEET.FaultRecord) in october
    assert (DATA["record/2026-10/1"], RDF.type, FLEET.FaultRecord) not in september


def test_a_fault_chronic_in_both_exports_is_persistent(tmp_path, taxonomy):
    # B is chronic only in September, so only A persists.
    dataset, _, _ = two_months(tmp_path, taxonomy, brakes(9) + brakes(9, "B", 11), brakes(10))
    assert across(dataset, FLEET.PersistentFault) == {(vehicle_code("A", SALT), C.Fren)}
    finding = next(dataset.graph(ACROSS).subjects(RDF.type, FLEET.PersistentFault))
    based_on = set(dataset.graph(ACROSS).objects(finding, FLEET.basedOn))
    assert {DATA["record/2026-09/1"], DATA["record/2026-10/3"]} <= based_on and len(based_on) == 6


def test_a_repair_closed_in_one_export_that_fails_in_the_next_did_not_hold(tmp_path, taxonomy):
    september = [row(1, "A", 1000, "KLİMA SOĞUTMUYOR", "25.09.2026 10:00"),
                 row(2, "B", 1000, "KLİMA SOĞUTMUYOR", "05.09.2026 10:00"),                        # too long ago
                 row(3, "C", 1000, "KLİMA SOĞUTMUYOR", "25.09.2026 10:00", status="Araç Serviste")]  # never closed
    october = [row(1, "A", 1400, "ARKA KLİMA ARIZASI", "04.10.2026 10:00"),
               row(2, "B", 1400, "KLİMA SOĞUTMUYOR", "04.10.2026 10:00"),
               row(3, "C", 1400, "KLİMA SOĞUTMUYOR", "04.10.2026 10:00")]
    dataset, periods, _ = two_months(tmp_path, taxonomy, september, october)
    assert across(dataset, FLEET.RepeatAfterRepair) == {(vehicle_code("A", SALT), C.Iklimlendirme)}
    # Neither export alone could see it.
    for period in periods:
        assert not set(dataset.graph(period.graph).subjects(RDF.type, FLEET.RepeatAfterRepair))


def test_a_record_both_exports_hold_is_one_record(tmp_path, taxonomy):
    shared = row(1, "A", 1000, "KLİMA SOĞUTMUYOR", "01.10.2026 09:00")
    september = [row(2, "A", 900, "LASTİK PATLAK", "20.09.2026 10:00"), shared]
    october = [dict(shared, No="7"), row(1, "A", 1400, "KLİMA SOĞUTMUYOR", "06.10.2026 10:00")]
    dataset, periods, _ = two_months(tmp_path, taxonomy, september, october)
    assert [p.stats.seen_before for p in periods] == [0, 1]
    assert len(set(dataset.subjects(RDF.type, FLEET.FaultRecord))) == 3
    # October's own rule already finds the repeat of the shared record; R8 must not repeat it.
    assert not across(dataset, FLEET.RepeatAfterRepair)
    assert set(dataset.graph(periods[1].graph).subjects(RDF.type, FLEET.RepeatAfterRepair))


def test_every_cross_export_finding_names_its_records_rule_and_run(tmp_path, taxonomy):
    dataset, periods, _ = two_months(tmp_path, taxonomy, brakes(9), brakes(10))
    graph = dataset.graph(ACROSS)
    findings = set(graph.subjects(RDF.type, FLEET.PersistentFault))
    assert findings
    for finding in findings:
        assert graph.value(finding, FLEET.inferredBy) == RULE.R7
        assert graph.value(finding, FLEET.basedOn) is not None
        assert graph.value(finding, PROV.wasGeneratedBy) is not None
    # Every export graph says which file it came from, by hash only.
    for period in periods:
        source = dataset.value(period.graph, PROV.wasDerivedFrom)
        assert len(str(dataset.value(source, FLEET.sha256))) == 64


def test_history_report_lists_the_persistent_fault_and_the_change(tmp_path, taxonomy):
    dataset, periods, added = two_months(tmp_path, taxonomy, brakes(9), brakes(10) + [row(9, "D", 5, "LASTİK PATLAK", "09.10.2026 10:00")])
    report = history_report(dataset, periods, added)
    line = next(l for l in report.splitlines() if "| R7 |" in l)
    assert vehicle_code("A", SALT) in line and "3 (#1, #2, #3)" in line
    assert "| Fren sistemi | 3 (100.0%) | 3 (75.0%) | -25.0 |" in report


def test_two_exports_of_the_same_month_are_refused(tmp_path, taxonomy):
    exports = [export(tmp_path, "a.xlsx", brakes(9)), export(tmp_path, "b.xlsx", brakes(9, "B"))]
    with pytest.raises(ValueError, match="same month"):
        build_dataset(exports, taxonomy, SALT)


def test_history_command_writes_the_dataset_without_plates(tmp_path):
    first, _ = export(tmp_path, "first.xlsx", brakes(9, "34 TEST 01"))
    second, _ = export(tmp_path, "second.xlsx", brakes(10, "34 TEST 01"))
    out = tmp_path / "out"
    assert main(["history", str(first), str(second), "--out", str(out), "--salt", str(tmp_path / "salt")]) == 0
    trig = (out / "history.trig").read_text(encoding="utf-8")
    assert "TEST" not in trig and "first.xlsx" not in trig and "graph/2026-09" in trig
    assert "## 3. Persistent faults (rule R7): 1" in (out / "history.md").read_text(encoding="utf-8")
    assert main(["history", str(first), str(first), "--out", str(tmp_path / "again"), "--salt", str(tmp_path / "salt")]) == 2
    assert not (tmp_path / "again").exists()
