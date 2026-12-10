"""Inference rules: Python registers them, the graph runs them.

Each rule is a function that returns a SPARQL CONSTRUCT query. The @rule
decorator records it, and infer() applies every rule again and again until a
whole round adds nothing new (a fixed point). A rule may therefore build on
what another rule concluded: R2 needs the systems that R1 inferred.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from rdflib import Dataset, Graph, Literal, Namespace
from rdflib.namespace import RDF, RDFS, SKOS

from .taxonomy import CONCEPT, FLEET

RULE = Namespace("https://github.com/Aleycode/fleetcheck/rule/")
CHRONIC_MIN_DAYS = 3   # faults of one system on this many different days
REPEAT_WINDOW_DAYS = 14  # a closed fault that comes back within this many days
CLOSED = "Görev Tamamlandı"

_PREFIXES = f"""
PREFIX fleet: <{FLEET}>
PREFIX c:     <{CONCEPT}>
PREFIX rule:  <{RULE}>
PREFIX skos:  <{SKOS}>
"""


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    query: str


RULES: list[Rule] = []         # run on one export
CROSS_RULES: list[Rule] = []   # run on a dataset of several exports, across their named graphs


def rule(id: str, title: str, registry: list[Rule] | None = None) -> Callable[[Callable[[], str]], Callable[[], str]]:
    """Register the decorated function's SPARQL query as an inference rule."""

    def register(function: Callable[[], str]) -> Callable[[], str]:
        (RULES if registry is None else registry).append(Rule(id, title, _PREFIXES + function()))
        return function

    return register


@rule("R1", "A record concerns the system its components belong to")
def concerns_system() -> str:
    # skos:broader* climbs the hierarchy: brake pad -> brake system.
    return """
    CONSTRUCT { ?record fleet:concernsSystem ?system }
    WHERE {
        ?record fleet:hasComplaint/fleet:aboutComponent ?component .
        ?component skos:broader* ?system .
        ?system skos:topConceptOf c:components .
    }"""


@rule("R2", "A fault in a safety-critical system is a safety-critical fault")
def safety_critical() -> str:
    return """
    CONSTRUCT { ?record a fleet:SafetyCriticalFault }
    WHERE { ?record fleet:concernsSystem ?system . ?system fleet:safetyCritical true . }"""


@rule("R3", "A safety-critical fault that is not closed is open")
def open_safety_critical() -> str:
    return f"""
    CONSTRUCT {{ ?record a fleet:OpenSafetyCriticalFault }}
    WHERE {{
        ?record a fleet:SafetyCriticalFault ; fleet:status ?status .
        FILTER (?status != "{CLOSED}")
    }}"""


# A record counts towards a chronic fault through a component of the system,
# unless that component stands for accident damage: a crash, the control after
# its repair and a repeated job are one event, not a fault that keeps returning.
_RECURRING = """
                ?record fleet:hasComplaint/fleet:aboutComponent ?component .
                ?component skos:broader* ?system .
                ?system skos:topConceptOf c:components ; fleet:isFault true .
                FILTER NOT EXISTS { ?component fleet:accidentDamage true }"""


@rule("R4", f"Faults of one system on {CHRONIC_MIN_DAYS} or more days make it chronic for that vehicle")
def chronic_fault() -> str:
    return f"""
    CONSTRUCT {{
        ?finding a fleet:ChronicFault ;
            fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
            fleet:recordCount ?days ; fleet:inferredBy rule:R4 .
    }}
    WHERE {{
        {{
            SELECT ?vehicle ?system (COUNT(DISTINCT ?day) AS ?days) WHERE {{
                ?record fleet:vehicle ?vehicle ; fleet:dayNumber ?day .
                {_RECURRING}
            }}
            GROUP BY ?vehicle ?system
            HAVING (COUNT(DISTINCT ?day) >= {CHRONIC_MIN_DAYS})
        }}
        BIND (IRI(CONCAT(STR(?vehicle), "/chronic/", STRAFTER(STR(?system), STR(c:)))) AS ?finding)
    }}"""


@rule("R5", "A chronic fault is based on every record of that vehicle and system")
def chronic_evidence() -> str:
    return """
    CONSTRUCT { ?finding fleet:basedOn ?record }
    WHERE {
        ?finding a fleet:ChronicFault ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system .
        ?record fleet:vehicle ?vehicle .
        """ + _RECURRING + """
    }"""


# The repeat rule asks for the same component, not only the same system. When
# 50 findings of the system-level rule were read against their notes, 32 were
# the same fault coming back; of the 37 that shared a component, 30 were.
@rule("R6", f"A closed fault whose component fails again within {REPEAT_WINDOW_DAYS} days did not hold")
def repeat_after_repair() -> str:
    return f"""
    CONSTRUCT {{
        ?finding a fleet:RepeatAfterRepair ;
            fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
            fleet:basedOn ?earlier, ?later ; fleet:inferredBy rule:R6 .
    }}
    WHERE {{
        ?earlier fleet:vehicle ?vehicle ; fleet:hasComplaint/fleet:aboutComponent ?component ;
                 fleet:status "{CLOSED}" ; fleet:dayNumber ?day1 .
        ?later   fleet:vehicle ?vehicle ; fleet:hasComplaint/fleet:aboutComponent ?component ;
                 fleet:dayNumber ?day2 .
        ?component skos:broader* ?system .
        ?system skos:topConceptOf c:components ; fleet:isFault true .
        FILTER (?day2 > ?day1 && ?day2 - ?day1 <= {REPEAT_WINDOW_DAYS})
        BIND (IRI(CONCAT(STR(?later), "/repeat/", STRAFTER(STR(?system), STR(c:)))) AS ?finding)
    }}"""


# The two rules below read several exports at once. Each export is a named
# graph, and GRAPH ?g says which export a statement comes from.
@rule("R7", "A system chronic for a vehicle in more than one export is a persistent fault", CROSS_RULES)
def persistent_fault() -> str:
    # One export's rules give the chronic fault of a vehicle and system the
    # same name in every export, so the same name in two graphs is the join.
    return """
    CONSTRUCT {
        ?finding a fleet:PersistentFault ;
            fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
            fleet:basedOn ?record ; fleet:inferredBy rule:R7 .
    }
    WHERE {
        GRAPH ?first  { ?chronic a fleet:ChronicFault ; fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system . }
        GRAPH ?second { ?chronic a fleet:ChronicFault . }
        FILTER (?first != ?second)
        GRAPH ?either { ?chronic fleet:basedOn ?record . }
        BIND (IRI(CONCAT(STR(?vehicle), "/persistent/", STRAFTER(STR(?system), STR(c:)))) AS ?finding)
    }"""


@rule("R8", f"A fault closed in one export whose component fails again within {REPEAT_WINDOW_DAYS} days "
            "in the next export did not hold", CROSS_RULES)
def repeat_across_exports() -> str:
    # R6 sees one export, so it misses a repair at the end of a month that
    # fails at the start of the next. A record both exports hold is left to R6.
    return f"""
    CONSTRUCT {{
        ?finding a fleet:RepeatAfterRepair ;
            fleet:aboutVehicle ?vehicle ; fleet:aboutSystem ?system ;
            fleet:basedOn ?earlier, ?later ; fleet:inferredBy rule:R8 .
    }}
    WHERE {{
        GRAPH ?before {{
            ?earlier fleet:vehicle ?vehicle ; fleet:hasComplaint/fleet:aboutComponent ?component ;
                     fleet:status "{CLOSED}" ; fleet:dayNumber ?day1 .
        }}
        GRAPH ?after {{
            ?later fleet:vehicle ?vehicle ; fleet:hasComplaint/fleet:aboutComponent ?component ;
                   fleet:dayNumber ?day2 .
        }}
        FILTER (?before != ?after && ?day2 > ?day1 && ?day2 - ?day1 <= {REPEAT_WINDOW_DAYS})
        FILTER NOT EXISTS {{ GRAPH ?before {{ ?later a fleet:FaultRecord }} }}
        FILTER NOT EXISTS {{ GRAPH ?after {{ ?earlier a fleet:FaultRecord }} }}
        ?component skos:broader* ?system .
        ?system skos:topConceptOf c:components ; fleet:isFault true .
        BIND (IRI(CONCAT(STR(?later), "/repeat/", STRAFTER(STR(?system), STR(c:)))) AS ?finding)
    }}"""


def declare(graph: Graph, rules: list[Rule]) -> None:
    """Describe the rules in the graph, so a finding can point at the one that made it."""
    for r in rules:
        graph.add((RULE[r.id], RDF.type, FLEET.Rule))
        graph.add((RULE[r.id], RDFS.label, Literal(r.title, lang="en")))


def infer(graph: Graph, max_rounds: int = 10) -> dict[str, int]:
    """Apply every rule until nothing new is concluded.

    Returns how many new triples each rule added.
    """
    added = {r.id: 0 for r in RULES}
    declare(graph, RULES)
    for _ in range(max_rounds):
        new_this_round = 0
        for r in RULES:
            for triple in list(graph.query(r.query)):
                if triple not in graph:
                    graph.add(triple)
                    added[r.id] += 1
                    new_this_round += 1
        if new_this_round == 0:
            break
    return added


def infer_across(dataset: Dataset, into: Graph) -> dict[str, int]:
    """Apply the rules that cross exports; what they conclude goes into `into`."""
    added = {r.id: 0 for r in CROSS_RULES}
    for r in CROSS_RULES:
        for triple in list(dataset.query(r.query)):
            if triple not in into:
                into.add(triple)
                added[r.id] += 1
    return added
