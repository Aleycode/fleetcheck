"""Write the findings as a Markdown report, every table from a SPARQL query."""
from __future__ import annotations

from collections import Counter

from rdflib import Graph
from rdflib.namespace import SKOS

from .graph import ImportStats
from .rules import RULES
from .taxonomy import CONCEPT, FLEET
from .validate import Violation, summary

NS = {"fleet": FLEET, "skos": SKOS, "c": CONCEPT}

SYSTEMS = """
SELECT ?label (COUNT(DISTINCT ?record) AS ?records) (COUNT(DISTINCT ?vehicle) AS ?vehicles) WHERE {
    ?record fleet:concernsSystem ?system ; fleet:vehicle ?vehicle .
    ?system skos:prefLabel ?label .
} GROUP BY ?label ORDER BY DESC(?records)"""

COMPONENTS = """
SELECT ?label (COUNT(DISTINCT ?record) AS ?records) WHERE {
    ?record fleet:hasComplaint/fleet:aboutComponent ?component .
    ?component skos:prefLabel ?label .
} GROUP BY ?label ORDER BY DESC(?records) LIMIT 15"""

CHRONIC = """
SELECT ?vehicle ?brand ?label ?days WHERE {
    ?finding a fleet:ChronicFault ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
             fleet:recordCount ?days .
    ?system skos:prefLabel ?label .
    OPTIONAL { ?vehicle fleet:brand ?brand }
} ORDER BY DESC(?days) ?label ?vehicle"""

REPEATS = """
SELECT ?label (COUNT(DISTINCT ?finding) AS ?repeats) (COUNT(DISTINCT ?vehicle) AS ?vehicles) WHERE {
    ?finding a fleet:RepeatAfterRepair ; fleet:aboutSystem ?system ; fleet:aboutVehicle ?vehicle .
    ?system skos:prefLabel ?label .
} GROUP BY ?label ORDER BY DESC(?repeats)"""

OPEN_CRITICAL = """
SELECT ?status (COUNT(DISTINCT ?record) AS ?records) (COUNT(DISTINCT ?vehicle) AS ?vehicles) WHERE {
    ?record a fleet:OpenSafetyCriticalFault ; fleet:status ?status ; fleet:vehicle ?vehicle .
} GROUP BY ?status ORDER BY DESC(?records)"""

BRAND_SYSTEM = """
SELECT ?brand ?label (COUNT(DISTINCT ?record) AS ?records) WHERE {
    ?record fleet:concernsSystem ?system ; fleet:vehicle ?vehicle .
    ?vehicle fleet:brand ?brand . ?system skos:prefLabel ?label ; fleet:isFault true .
} GROUP BY ?brand ?label"""

BRAND_TOTAL = """
SELECT ?brand (COUNT(DISTINCT ?record) AS ?records) WHERE {
    ?record fleet:vehicle ?vehicle . ?vehicle fleet:brand ?brand .
} GROUP BY ?brand"""


FINDINGS = """
SELECT ?finding ?kind ?vehicle ?label ?rule
       (GROUP_CONCAT(DISTINCT STRAFTER(STR(?record), "record/"); separator=", ") AS ?records) WHERE {
    ?finding a ?kind ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
             fleet:basedOn ?record ; fleet:inferredBy ?rule .
    FILTER (?kind IN (fleet:ChronicFault, fleet:RepeatAfterRepair))
    ?system skos:prefLabel ?label .
} GROUP BY ?finding ?kind ?vehicle ?label ?rule ORDER BY ?kind ?label ?vehicle"""

OPEN_RECORDS = """
SELECT ?record ?vehicle ?status (GROUP_CONCAT(DISTINCT ?label; separator=", ") AS ?systems) WHERE {
    ?record a fleet:OpenSafetyCriticalFault ; fleet:vehicle ?vehicle ; fleet:status ?status ;
            fleet:concernsSystem ?system .
    ?system fleet:safetyCritical true ; skos:prefLabel ?label .
} GROUP BY ?record ?vehicle ?status ORDER BY ?status ?vehicle"""


def _table(header: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def _code(iri: object) -> str:
    return str(iri).rsplit("/", 1)[-1]


def _numbers(records: object) -> str:
    numbers = str(records).split(", ")
    return ", ".join(sorted(numbers, key=lambda n: (not n.isdigit(), int(n) if n.isdigit() else 0, n)))


def findings(graph: Graph) -> str:
    """Every finding with its vehicle code, its system, its records and its rule."""
    def q(query: str) -> list:
        return list(graph.query(query, initNs=NS))

    rows = q(FINDINGS)
    out = ["# Findings and the records they rest on", "",
           "Record numbers are the Portal's fault numbers; vehicles are codes, not plates.", ""]
    for kind, title in ((FLEET.ChronicFault, "Chronic faults"), (FLEET.RepeatAfterRepair, "Repairs that did not hold")):
        mine = [r for r in rows if r.kind == kind]
        out += [f"## {title} ({len(mine)})", "",
                _table(["Vehicle", "System", "Records", "Rule"],
                       [[_code(r.vehicle), r.label, _numbers(r.records), _code(r.rule)] for r in mine]), ""]
    critical = q(OPEN_RECORDS)
    out += [f"## Open safety-critical faults ({len(critical)})", "",
            _table(["Record", "Vehicle", "System", "Status", "Rule"],
                   [[_code(r.record), _code(r.vehicle), r.systems, r.status, "R2, R3"] for r in critical]), ""]
    return "\n".join(out)


def build(graph: Graph, stats: ImportStats, violations: list[Violation], added: dict[str, int]) -> str:
    def q(query: str) -> list:
        return list(graph.query(query, initNs=NS))

    out = ["# Fleet fault knowledge graph: run report", ""]
    out += [
        "## 1. From free text to concepts",
        "",
        f"- Fault records read: **{stats.records}**",
        f"- Records linked to at least one concept: **{stats.linked}** ({stats.coverage:.1%})",
        f"- Complaints extracted: **{stats.complaints}** "
        + "(" + ", ".join(f"{name} {count}" for name, count in sorted(stats.methods.items())) + ")",
        f"- Wordings left for review: **{len(stats.unlinked)}**",
        "",
    ]
    out += ["## 2. Faults by system", "", _table(["System", "Records", "Vehicles"], [list(r) for r in q(SYSTEMS)]), ""]
    out += ["## 3. Most frequent components", "", _table(["Component", "Records"], [list(r) for r in q(COMPONENTS)]), ""]

    chronic = q(CHRONIC)
    per_system = Counter(str(r.label) for r in chronic)
    out += [
        "## 4. Chronic faults (rule R4)",
        "",
        f"**{len(chronic)}** vehicle-system pairs on **{len({r.vehicle for r in chronic})}** vehicles.",
        "",
        _table(["System", "Vehicles"], [[k, v] for k, v in per_system.most_common()]),
        "",
        "Worst cases (every finding with its records is in `findings.md`):",
        "",
        _table(["Vehicle", "Brand", "System", "Days with a fault"],
               [[_code(r.vehicle), r.brand or "", r.label, r.days] for r in chronic[:15]]),
        "",
    ]
    out += ["## 5. Repairs that did not hold (rule R6)", "",
            _table(["System", "Repeats", "Vehicles"], [list(r) for r in q(REPEATS)]), ""]
    out += ["## 6. Open safety-critical faults (rules R2, R3)", "",
            _table(["Status", "Records", "Vehicles"], [list(r) for r in q(OPEN_CRITICAL)]), ""]

    totals = {str(r.brand): int(r.records) for r in q(BRAND_TOTAL)}
    big = [brand for brand, n in totals.items() if n >= 100]
    share: dict[str, dict[str, float]] = {}
    for r in q(BRAND_SYSTEM):
        if str(r.brand) in big:
            share.setdefault(str(r.label), {})[str(r.brand)] = int(r.records) / totals[str(r.brand)]
    rows = sorted(share.items(), key=lambda item: -max(item[1].values()))
    out += [
        "## 7. Share of each brand's records by system",
        "",
        _table(["System"] + [f"{b} (n={totals[b]})" for b in big],
               [[label] + [f"{by.get(b, 0):.1%}" for b in big] for label, by in rows]),
        "",
    ]

    out += ["## 8. Data-quality gate (SHACL)", ""]
    records = {(v.severity, v.message): set() for v in violations}
    for v in violations:
        records[(v.severity, v.message)].add(v.record)
    out += [_table(["Severity", "Rule", "Records"],
                   [[sev, msg, len(records[(sev, msg)])] for (sev, msg), _ in summary(violations).most_common()]), ""]

    out += ["## 9. Rules applied", "",
            _table(["Rule", "Meaning", "New triples"], [[r.id, r.title, added.get(r.id, 0)] for r in RULES]), ""]
    return "\n".join(out)
