from rdflib.namespace import RDF

from fleetcheck.graph import build_graph, vehicle_code
from fleetcheck.rules import infer
from fleetcheck.taxonomy import CONCEPT as C, FLEET
from fleetcheck.validate import check

from conftest import row

SALT = b"test-salt"


def reasoned(taxonomy, matcher, rows):
    data, stats = build_graph(rows, matcher, SALT)
    graph = taxonomy.graph + data
    infer(graph)
    return graph, stats


def findings(graph, kind):
    return {(str(graph.value(f, FLEET.aboutVehicle)).rsplit("/", 1)[-1], graph.value(f, FLEET.aboutSystem))
            for f in graph.subjects(RDF.type, kind)}


def test_plate_never_reaches_the_graph(taxonomy, matcher):
    graph, _ = reasoned(taxonomy, matcher, [row(1, "34 ABC 123", 1000, "LASTİK PATLAK", "01.09.2026 10:00")])
    text = graph.serialize(format="turtle")
    assert "ABC" not in text and vehicle_code("34 ABC 123", SALT) in text
    assert vehicle_code("34abc123", SALT) == vehicle_code("34 ABC 123", SALT)


def test_different_wordings_of_one_system_make_a_chronic_fault(taxonomy, matcher):
    # Three different parts, never the same words: only the hierarchy joins them.
    rows = [
        row(1, "A", 1000, "FREN BALATA İKAZ", "01.09.2026 10:00"),
        row(2, "A", 1100, "EL FRENİ TUTMUYOR", "08.09.2026 10:00"),
        row(3, "A", 1200, "ABS İKAZ", "20.09.2026 10:00"),
        row(4, "B", 5000, "FREN BALATA İKAZ", "01.09.2026 10:00"),
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert findings(graph, FLEET.ChronicFault) == {(vehicle_code("A", SALT), C.Fren)}


def test_periodic_maintenance_is_never_chronic(taxonomy, matcher):
    rows = [row(i, "A", 1000 * i, "PERİYODİK BAKIM", f"0{i}.09.2026 10:00") for i in (1, 2, 3)]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert not findings(graph, FLEET.ChronicFault)


def test_accident_damage_is_never_chronic(taxonomy, matcher):
    # The unit: a crash and the controls after its repair are not a chronic fault.
    rows = [
        row(1, "A", 1000, "SAĞ YAN KISIM HASARI 28.8.2026", "01.09.2026 10:00"),
        row(2, "A", 1100, "HASAR SONRASI KONTROL", "08.09.2026 10:00"),
        row(3, "A", 1200, "SOL AYNA HASARI", "20.09.2026 10:00"),
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert not findings(graph, FLEET.ChronicFault)


def test_a_window_that_keeps_failing_is_still_chronic(taxonomy, matcher):
    rows = [row(i, "A", 1000 * i, "SOL ÖN CAM AÇILMIYOR", f"0{i}.09.2026 10:00") for i in (1, 2, 3)]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert findings(graph, FLEET.ChronicFault) == {(vehicle_code("A", SALT), C.KaportaCam)}


def test_same_day_duplicates_do_not_count_as_separate_days(taxonomy, matcher):
    rows = [row(i, "A", 1000, "LASTİK PATLAK", "01.09.2026 1%d:00" % i) for i in (1, 2, 3)]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert not findings(graph, FLEET.ChronicFault)


def test_closed_fault_that_returns_within_the_window_did_not_hold(taxonomy, matcher):
    rows = [
        row(1, "A", 1000, "KLİMA SOĞUTMUYOR", "01.09.2026 10:00"),
        row(2, "A", 1300, "ARKA KLİMA ARIZASI", "09.09.2026 10:00"),
        row(3, "B", 1000, "KLİMA SOĞUTMUYOR", "01.09.2026 10:00"),
        row(4, "B", 1900, "KLİMA SOĞUTMUYOR", "28.09.2026 10:00"),  # outside 14 days
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert findings(graph, FLEET.RepeatAfterRepair) == {(vehicle_code("A", SALT), C.Iklimlendirme)}


def test_another_part_of_the_same_system_is_not_a_repeat(taxonomy, matcher):
    # Found by reading 50 repeat findings: a blown bulb and a charging warning
    # are both electrical, but the second is not the first coming back.
    rows = [
        row(1, "A", 1000, "FAR AMPULÜ PATLAK", "01.09.2026 10:00"),
        row(2, "A", 1300, "ŞARJ SİSTEMİ UYARISI VERİYOR", "09.09.2026 10:00"),
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    assert not findings(graph, FLEET.RepeatAfterRepair)


def test_open_safety_critical_fault(taxonomy, matcher):
    rows = [
        row(1, "A", 1000, "FREN TUTMUYOR", "01.09.2026 10:00", status="Araç Serviste"),
        row(2, "B", 1000, "FREN TUTMUYOR", "01.09.2026 10:00"),
        row(3, "C", 1000, "KLİMA ARIZASI", "01.09.2026 10:00", status="Araç Serviste"),
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    open_records = {str(r).rsplit("/", 1)[-1] for r in graph.subjects(RDF.type, FLEET.OpenSafetyCriticalFault)}
    assert open_records == {"1"}


def test_shacl_flags_backward_and_unreadable_mileage(taxonomy, matcher):
    rows = [
        row(1, "A", 84300, "LASTİK PATLAK", "01.09.2026 10:00"),
        row(2, "A", 83900, "FREN BALATA İKAZ", "05.09.2026 10:00"),
        row(3, "B", "12.500", "LASTİK PATLAK", "01.09.2026 10:00"),
        row(4, "C", 500, "genel kontrol", "01.09.2026 10:00"),
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    by_record = {}
    for violation in check(graph):
        by_record.setdefault(violation.record.rsplit("/", 1)[-1], []).append(violation)
    assert any("backwards" in v.message for v in by_record["2"])
    assert "1" not in by_record
    assert by_record["3"][0].severity == "Violation"
    assert by_record["4"][0].severity == "Warning"


def test_every_finding_names_its_records_and_its_rule(taxonomy, matcher):
    rows = [
        row(1, "A", 1000, "FREN BALATA İKAZ", "01.09.2026 10:00"),
        row(2, "A", 1100, "EL FRENİ TUTMUYOR", "08.09.2026 10:00"),
        row(3, "A", 1200, "ABS İKAZ", "20.09.2026 10:00"),
    ]
    graph, _ = reasoned(taxonomy, matcher, rows)
    all_findings = set(graph.subjects(RDF.type, FLEET.ChronicFault)) | set(graph.subjects(RDF.type, FLEET.RepeatAfterRepair))
    assert all_findings
    for finding in all_findings:
        assert graph.value(finding, FLEET.basedOn) is not None
        assert graph.value(finding, FLEET.inferredBy) is not None
