"""Several exports in one dataset: each export a named graph, rules that cross them.

One run reads one month and forgets it. Here every export keeps its own named
graph, with its records and the findings the rules drew from that export
alone, so a query can ask which export says what: a fault that is chronic in
two graphs, or a repair closed in one graph that failed again in the next.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from rdflib import Dataset, Graph, Literal, URIRef
from rdflib.namespace import RDF

from . import __version__
from .graph import DATA, DATE_FORMAT, ImportStats, build_graph
from .matcher import Matcher
from .provenance import PROV, file_sha256
from .rules import CROSS_RULES, RULE, RULES, declare, infer, infer_across
from .taxonomy import CONCEPT, FLEET, Taxonomy

ACROSS = DATA["graph/across"]  # what only the cross-export rules concluded


@dataclass
class Period:
    """One export after it was read: its month, its named graph and its counts."""

    name: str  # "2026-09"
    graph: URIRef
    stats: ImportStats
    added: dict[str, int]


def period_of(rows: list[dict[str, str]]) -> str:
    """The month most of the rows fall in: an export of September may hold the first of October."""
    months: Counter[str] = Counter()
    for row in rows:
        try:
            months[datetime.strptime(row.get("Arıza Tarihi", ""), DATE_FORMAT).strftime("%Y-%m")] += 1
        except ValueError:
            continue
    if not months:
        raise ValueError("no row has a readable date")
    return months.most_common(1)[0][0]


def build_dataset(exports: list[tuple[Path, list[dict[str, str]]]], taxonomy: Taxonomy, salt: bytes,
                  started: datetime | None = None) -> tuple[Dataset, list[Period], dict[str, int]]:
    """Read the exports oldest first, reason on each, then reason across them."""
    started = started or datetime.now(timezone.utc)
    dated = sorted(((period_of(rows), path, rows) for path, rows in exports), key=lambda item: item[0])
    names = [name for name, _, _ in dated]
    if len(set(names)) != len(names):
        raise ValueError("two exports cover the same month: " + ", ".join(sorted(set(names))))

    # default_union: a pattern outside GRAPH {} sees every graph, the taxonomy included.
    dataset = Dataset(default_union=True)
    for prefix, namespace in (("fleet", FLEET), ("c", CONCEPT), ("d", DATA), ("prov", PROV)):
        dataset.bind(prefix, namespace)
    common = dataset.default_graph
    for triple in taxonomy.graph:
        common.add(triple)
    declare(common, RULES + CROSS_RULES)

    run = DATA[f"run/{started.strftime('%Y%m%dT%H%M%SZ')}"]
    common.add((run, RDF.type, FLEET.CheckRun))
    common.add((run, PROV.startedAtTime, Literal(started)))
    common.add((run, FLEET.toolVersion, Literal(__version__)))
    for r in RULES + CROSS_RULES:
        common.add((run, PROV.used, RULE[r.id]))

    matcher = Matcher(taxonomy)
    known: dict[tuple[str, str, str], URIRef] = {}
    periods: list[Period] = []
    for name, path, rows in dated:
        data, stats = build_graph(rows, matcher, salt, prefix=name, known=known)
        known.update(stats.keys)
        reasoned = taxonomy.graph + data  # one export alone, exactly as `fleetcheck run` sees it
        added = infer(reasoned)
        graph_name = DATA[f"graph/{name}"]
        named = dataset.graph(graph_name)
        for triple in reasoned - common:
            named.add(triple)
        for finding in set(named.subjects(FLEET.inferredBy, None)):
            named.add((finding, PROV.wasGeneratedBy, run))

        sha = file_sha256(path)
        source = DATA[f"export/{sha[:16]}"]
        common.add((source, RDF.type, FLEET.Export))
        common.add((source, FLEET.sha256, Literal(sha)))
        common.add((graph_name, RDF.type, FLEET.ExportGraph))
        common.add((graph_name, FLEET.period, Literal(name)))
        common.add((graph_name, PROV.wasDerivedFrom, source))
        common.add((graph_name, PROV.wasGeneratedBy, run))
        common.add((run, PROV.used, source))
        periods.append(Period(name, graph_name, stats, added))

    across = dataset.graph(ACROSS)
    added = infer_across(dataset, across)
    common.add((ACROSS, PROV.wasGeneratedBy, run))
    for period in periods:
        common.add((ACROSS, PROV.wasDerivedFrom, period.graph))
    for finding in set(across.subjects(FLEET.inferredBy, None)):
        across.add((finding, PROV.wasGeneratedBy, run))
    common.add((run, PROV.endedAtTime, Literal(datetime.now(timezone.utc))))
    return dataset, periods, added
