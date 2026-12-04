from rdflib.namespace import RDF

from fleetcheck.graph import build_graph
from fleetcheck.learn import learn
from fleetcheck.matcher import Matcher
from fleetcheck.provenance import PROV, record_run
from fleetcheck.rules import infer
from fleetcheck.taxonomy import CONCEPT as C, FLEET, ONTOLOGY_DIR, Taxonomy
from fleetcheck.validate import check
from fleetcheck.xlsx_reader import write_sheet

from conftest import row


def test_every_finding_is_generated_by_a_run_that_used_the_export(taxonomy, matcher, tmp_path):
    export = tmp_path / "export.xlsx"
    export.write_bytes(b"not a real export, only bytes to hash")
    rows = [row(i, "A", 1000 + i, "FREN BALATA İKAZ", f"0{i}.09.2026 10:00") for i in (1, 2, 3)]
    data, _ = build_graph(rows, matcher, b"salt")
    graph = taxonomy.graph + data
    infer(graph)
    run = record_run(graph, export)

    source = next(s for s in graph.objects(run, PROV.used) if (s, RDF.type, FLEET.Export) in graph)
    assert len(str(graph.value(source, FLEET.sha256))) == 64
    assert "export.xlsx" not in graph.serialize(format="turtle")
    chronic = list(graph.subjects(RDF.type, FLEET.ChronicFault))
    assert chronic and all((f, PROV.wasGeneratedBy, run) in graph for f in chronic)


def test_clean_synthetic_sample_conforms_to_the_shapes(taxonomy, matcher):
    rows = [row(1, "A", 1000, "LASTİK PATLAK", "01.09.2026 10:00"),
            row(2, "A", 1500, "KLİMA SOĞUTMUYOR", "09.09.2026 10:00")]
    data, _ = build_graph(rows, matcher, b"salt")
    assert check(taxonomy.graph + data) == []


def test_review_queue_answers_become_labels(tmp_path):
    # Work on a copy of the ontology so the test never edits the real taxonomy.
    for path in ONTOLOGY_DIR.glob("*.ttl"):
        if path.name != "learned.ttl":
            (tmp_path / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    assert not Matcher(Taxonomy.load(tmp_path)).complaints("kedi gözü yanmıyor")[0]

    queue = tmp_path / "review_queue.xlsx"
    write_sheet(queue, ["record", "wording", "concept"], [
        ["17", "kedi gozu yanmiyor", "Stop ve park lambası"],
        ["18", "genel kontrol", ""],
        ["19", "bir sey", "Olmayan Kavram"],
    ])
    added, unknown = learn(queue, tmp_path)
    assert (added, unknown) == (1, ["Olmayan Kavram"])
    complaints, _ = Matcher(Taxonomy.load(tmp_path)).complaints("KEDİ GÖZÜ YANMIYOR")
    assert complaints[0].component == C.StopLambasi
