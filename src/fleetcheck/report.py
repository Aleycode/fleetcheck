"""Write the findings as a Markdown report, every table from a SPARQL query."""
from __future__ import annotations

from collections import Counter

from rdflib import Dataset, Graph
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
           "Record numbers are the row numbers in the export's No column; vehicles are codes, not plates.", ""]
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


# --- several exports in one dataset -------------------------------------------------

TREND = """
SELECT ?period ?label (COUNT(DISTINCT ?record) AS ?records) WHERE {
    ?graph fleet:period ?period .
    GRAPH ?graph { ?record fleet:concernsSystem ?system . }
    ?system skos:prefLabel ?label ; fleet:isFault true .
} GROUP BY ?period ?label"""

PERSISTENT = """
SELECT ?vehicle ?brand ?label ?period ?days
       (GROUP_CONCAT(DISTINCT STRAFTER(STR(?record), "record/"); separator=", ") AS ?records) WHERE {
    ?finding a fleet:PersistentFault ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system .
    ?system skos:prefLabel ?label .
    ?graph fleet:period ?period .
    GRAPH ?graph {
        ?chronic a fleet:ChronicFault ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
                 fleet:recordCount ?days ; fleet:basedOn ?record .
    }
    OPTIONAL { ?vehicle fleet:brand ?brand }
} GROUP BY ?vehicle ?brand ?label ?period ?days ORDER BY ?label ?vehicle ?period"""

ACROSS_REPEATS = """
SELECT ?vehicle ?label ?earlier ?later ?gap WHERE {
    ?finding a fleet:RepeatAfterRepair ; fleet:inferredBy rule:R8 ;
             fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ; fleet:basedOn ?earlier, ?later .
    ?earlier fleet:dayNumber ?day1 . ?later fleet:dayNumber ?day2 .
    FILTER (?day2 > ?day1 && STRSTARTS(STR(?finding), CONCAT(STR(?later), "/")))
    BIND (?day2 - ?day1 AS ?gap)
    ?system skos:prefLabel ?label .
} ORDER BY ?label ?vehicle ?gap"""

CHRONIC_EVERY_EXPORT = """
SELECT ?vehicle ?brand ?period (GROUP_CONCAT(DISTINCT ?label; separator=", ") AS ?systems) WHERE {
    ?graph fleet:period ?period .
    GRAPH ?graph { ?finding a fleet:ChronicFault ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system . }
    ?system skos:prefLabel ?label .
    OPTIONAL { ?vehicle fleet:brand ?brand }
    FILTER NOT EXISTS {
        ?other fleet:period ?missing .
        FILTER NOT EXISTS { GRAPH ?other { ?any a fleet:ChronicFault ; fleet:aboutVehicle ?vehicle . } }
    }
} GROUP BY ?vehicle ?brand ?period ORDER BY ?vehicle ?period"""

CHRONIC_PER_PERIOD = """
SELECT ?period (COUNT(DISTINCT ?finding) AS ?findings) WHERE {
    ?graph fleet:period ?period .
    GRAPH ?graph { ?finding a fleet:ChronicFault . }
} GROUP BY ?period"""


def _record(iri: object) -> str:
    """d:record/2026-09/17 is row 17 of the September export."""
    period, _, number = str(iri).split("record/", 1)[1].partition("/")
    return f"{period} #{number}"


def history(dataset: Dataset, periods: list, added: dict[str, int]) -> str:
    """What only several exports together can show, every table from a query over the named graphs."""
    from .rules import CROSS_RULES, RULE

    def q(query: str) -> list:
        return list(dataset.query(query, initNs={**NS, "rule": RULE}))

    names = [p.name for p in periods]
    chronic = {str(r.period): int(r.findings) for r in q(CHRONIC_PER_PERIOD)}
    out = ["# Fleet fault knowledge graph: several exports together", "",
           "Each export is a named graph. Record numbers are `period #row`: the row number in that",
           "export's No column. Vehicles are codes, not plates.", "",
           "## 1. Exports loaded", "",
           _table(["Period", "Records", "Already in an earlier export", "Linked", "Chronic faults"],
                  [[p.name, p.stats.records, p.stats.seen_before, f"{p.stats.coverage:.1%}", chronic.get(p.name, 0)]
                   for p in periods]), ""]

    counts: dict[str, dict[str, int]] = {}
    for r in q(TREND):
        counts.setdefault(str(r.label), {})[str(r.period)] = int(r.records)
    totals = {p.name: p.stats.records for p in periods}
    rows = []
    for label, by in counts.items():
        shares = [by.get(n, 0) / totals[n] for n in names]
        rows.append((shares[-1] - shares[0], [label] + [f"{by.get(n, 0)} ({s:.1%})" for n, s in zip(names, shares)]
                     + [f"{(shares[-1] - shares[0]) * 100:+.1f}"]))
    rows.sort(key=lambda item: -item[0])
    out += ["## 2. Faults by system, export by export", "",
            "Records and their share of the export; the last column is the change of that share in",
            "percentage points from the first export to the last.", "",
            _table(["System"] + names + ["Change"], [cells for _, cells in rows]), ""]

    def rows_of(records: object, period: str) -> str:
        keys = sorted((r.partition("/")[0], int(r.partition("/")[2])) for r in str(records).split(", "))
        return ", ".join(f"#{n}" if p == period else f"{p} #{n}" for p, n in keys)

    cases: dict[tuple[str, str], dict] = {}
    for r in q(PERSISTENT):
        case = cases.setdefault((str(r.label), _code(r.vehicle)), {"brand": r.brand or "", "periods": {}})
        case["periods"][str(r.period)] = f"{r.days} ({rows_of(r.records, str(r.period))})"
    every: dict[str, dict] = {}
    for r in q(CHRONIC_EVERY_EXPORT):
        every.setdefault(_code(r.vehicle), {"brand": r.brand or "", "periods": {}})["periods"][str(r.period)] = r.systems
    out += [f"## 3. Persistent faults (rule R7): {len(cases)}", "",
            "The same system of the same vehicle is a chronic fault in more than one export.", "",
            _table(["Vehicle", "Brand", "System"] + [f"{n}: days (rows)" for n in names] + ["Rule"],
                   [[vehicle, case["brand"], label] + [case["periods"].get(n, "-") for n in names] + ["R7"]
                    for (label, vehicle), case in sorted(cases.items())]), "",
            f"Vehicles with a chronic fault in every export, whatever the system: **{len(every)}**", "",
            _table(["Vehicle", "Brand"] + [f"{n}: chronic systems" for n in names],
                   [[vehicle, case["brand"]] + [case["periods"].get(n, "-") for n in names]
                    for vehicle, case in sorted(every.items())]), ""]

    repeats = q(ACROSS_REPEATS)
    out += [f"## 4. Repairs that did not hold across two exports (rule R8): {len({r.later for r in repeats})} records", "",
            "Closed in one export; the same component failed again within fourteen days in the next.",
            "A run on one export cannot see these. One row for each closed record the later one repeats.", "",
            _table(["Vehicle", "System", "Closed record", "Came back as", "Days between", "Rule"],
                   [[_code(r.vehicle), r.label, _record(r.earlier), _record(r.later), r.gap, "R8"] for r in repeats]), ""]

    out += ["## 5. Rules that cross exports", "",
            _table(["Rule", "Meaning", "New triples"], [[r.id, r.title, added.get(r.id, 0)] for r in CROSS_RULES]), ""]
    return "\n".join(out)
