"""Run the SHACL data-quality gate with pySHACL."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF

SH = Namespace("http://www.w3.org/ns/shacl#")
SHAPES_DIR = Path(__file__).resolve().parents[2] / "shapes"


@dataclass(frozen=True)
class Violation:
    record: str
    severity: str  # "Violation" or "Warning"
    message: str


def check(graph: Graph, shapes_dir: Path = SHAPES_DIR) -> list[Violation]:
    shapes = Graph()
    for path in sorted(shapes_dir.glob("*.ttl")):
        shapes.parse(path, format="turtle")
    _, report, _ = validate(graph, shacl_graph=shapes, inference="none", advanced=True)
    found = set()
    for result in report.subjects(RDF.type, SH.ValidationResult):
        found.add(
            Violation(
                record=str(report.value(result, SH.focusNode)),
                severity=str(report.value(result, SH.resultSeverity)).rsplit("#", 1)[-1],
                message=str(report.value(result, SH.resultMessage)),
            )
        )
    return sorted(found, key=lambda v: (v.severity, v.message, v.record))


def summary(violations: list[Violation]) -> Counter:
    return Counter((v.severity, v.message) for v in violations)
