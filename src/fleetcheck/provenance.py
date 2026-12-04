"""Record with PROV-O which export and which run produced each finding."""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS

from . import __version__
from .graph import DATA
from .taxonomy import FLEET

PROV = Namespace("http://www.w3.org/ns/prov#")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def record_run(graph: Graph, export: Path, started: datetime | None = None) -> URIRef:
    """Describe this run and attach every finding to it.

    The export is named by its hash only, so the same file always gives the
    same entity and its name (which may hold a date or a person) stays out.
    """
    started = started or datetime.now(timezone.utc)
    sha = file_sha256(export)
    source = DATA[f"export/{sha[:16]}"]
    run = DATA[f"run/{started.strftime('%Y%m%dT%H%M%SZ')}"]
    graph.bind("prov", PROV)

    graph.add((source, RDF.type, FLEET.Export))
    graph.add((source, FLEET.sha256, Literal(sha)))
    graph.add((run, RDF.type, FLEET.CheckRun))
    graph.add((run, PROV.startedAtTime, Literal(started)))
    graph.add((run, PROV.used, source))
    graph.add((run, FLEET.toolVersion, Literal(__version__)))
    for rule in graph.subjects(RDF.type, FLEET.Rule):
        graph.add((run, PROV.used, rule))

    finding_classes = {FLEET.Finding} | set(graph.subjects(RDFS.subClassOf, FLEET.Finding))
    for finding_class in finding_classes:
        for finding in graph.subjects(RDF.type, finding_class):
            graph.add((finding, PROV.wasGeneratedBy, run))
    graph.add((run, PROV.endedAtTime, Literal(datetime.now(timezone.utc))))
    return run
