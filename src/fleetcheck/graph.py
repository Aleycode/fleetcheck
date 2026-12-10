"""Turn the rows of a Portal export into an RDF graph.

Personal data never enters the graph: the plate becomes a keyed hash, and the
driver, the station and the raw description are left out altogether.
"""
from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

from .matcher import Matcher
from .taxonomy import CONCEPT, FLEET

DATA = Namespace("https://github.com/Aleycode/fleetcheck/data/")
DATE_FORMAT = "%d.%m.%Y %H:%M"


def vehicle_code(plate: str, salt: bytes) -> str:
    """A stable code for a plate that cannot be turned back into the plate."""
    normalised = "".join(plate.upper().split()).encode("utf-8")
    return "V" + hmac.new(salt, normalised, hashlib.sha256).hexdigest()[:8].upper()


@dataclass
class ImportStats:
    records: int = 0
    linked: int = 0
    complaints: int = 0
    methods: dict[str, int] = field(default_factory=dict)
    unlinked: list[tuple[str, str]] = field(default_factory=list)  # (record number, wording)
    seen_before: int = 0  # rows an earlier export already held
    keys: dict[tuple[str, str, str], URIRef] = field(default_factory=dict)

    @property
    def coverage(self) -> float:
        return self.linked / self.records if self.records else 0.0


def build_graph(rows: Iterable[dict[str, str]], matcher: Matcher, salt: bytes, prefix: str = "",
                known: dict[tuple[str, str, str], URIRef] | None = None) -> tuple[Graph, ImportStats]:
    """One export as a graph.

    The export's No column is only a row number, so two exports both have a
    row 1. When several exports are loaded, `prefix` (the export's period)
    keeps their records apart, and `known` holds the records of the earlier
    exports: a row with the same vehicle, minute and mileage is the same
    record and keeps the name it already has.
    """
    graph = Graph()
    graph.bind("fleet", FLEET)
    graph.bind("c", CONCEPT)
    graph.bind("d", DATA)
    stats = ImportStats()

    for row in rows:
        stats.records += 1
        number = row.get("No") or str(stats.records)
        code = vehicle_code(row.get("Plaka", ""), salt)
        vehicle = DATA[f"vehicle/{code}"]
        key = (code, row.get("Arıza Tarihi", ""), row.get("KM", ""))
        record = (known or {}).get(key)
        if record is None:
            record = DATA[f"record/{prefix}/{number}" if prefix else f"record/{number}"]
        else:
            stats.seen_before += 1
        stats.keys[key] = record

        graph.add((record, RDF.type, FLEET.FaultRecord))
        graph.add((record, FLEET.vehicle, vehicle))
        graph.add((vehicle, RDF.type, FLEET.Vehicle))
        if row.get("Marka"):
            graph.add((vehicle, FLEET.brand, Literal(row["Marka"])))
        if row.get("Son Durum"):
            graph.add((record, FLEET.status, Literal(row["Son Durum"])))
        if row.get("KM", "").isdigit():
            graph.add((record, FLEET.mileage, Literal(int(row["KM"]))))
        try:
            reported = datetime.strptime(row.get("Arıza Tarihi", ""), DATE_FORMAT)
        except ValueError:
            reported = None
        if reported:
            graph.add((record, FLEET.reportedAt, Literal(reported)))
            graph.add((record, FLEET.dayNumber, Literal(reported.toordinal())))

        complaints, unlinked = matcher.complaints(row.get("Açıklama", ""))
        stats.unlinked.extend((number, wording) for wording in unlinked)
        stats.linked += bool(complaints)
        for index, complaint in enumerate(complaints, start=1):
            stats.complaints += 1
            stats.methods[complaint.method] = stats.methods.get(complaint.method, 0) + 1
            node = URIRef(f"{record}/complaint/{index}")
            graph.add((record, FLEET.hasComplaint, node))
            graph.add((node, RDF.type, FLEET.Complaint))
            graph.add((node, FLEET.aboutComponent, complaint.component))
            graph.add((node, FLEET.matchMethod, Literal(complaint.method)))
            graph.add((node, FLEET.matchScore, Literal(complaint.score, datatype=XSD.decimal)))
            for symptom in complaint.symptoms:
                graph.add((node, FLEET.hasSymptom, symptom))
            for location in complaint.locations:
                graph.add((node, FLEET.hasLocation, location))
    return graph, stats
