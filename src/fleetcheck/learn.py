"""Feed the clerk's answers from the review queue back into the taxonomy.

The review queue is an Excel sheet with the columns record, wording, concept.
Every row whose third column names a concept becomes a skos:hiddenLabel in
ontology/learned.ttl, which the taxonomy loads with the other files.
"""
from __future__ import annotations

from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import SKOS

from .taxonomy import CONCEPT, ONTOLOGY_DIR, Taxonomy
from .text import fold
from .xlsx_reader import read_rows

LEARNED_FILE = "learned.ttl"


def find_concept(taxonomy: Taxonomy, name: str) -> URIRef | None:
    """A concept by its identifier ('Lastik') or its preferred label ('Fren balatası')."""
    wanted = fold(name.strip())
    for concept in set(taxonomy.graph.subjects(SKOS.inScheme, CONCEPT.components)):
        local = str(concept).rsplit("/", 1)[-1]
        if wanted in (fold(local), fold(taxonomy.pref_label(concept))):
            return concept
    return None


def learn(queue: Path, directory: Path = ONTOLOGY_DIR) -> tuple[int, list[str]]:
    """Returns how many labels were added and the concept names it did not know."""
    taxonomy = Taxonomy.load(directory)
    target = directory / LEARNED_FILE
    learned = Graph()
    learned.bind("skos", SKOS)
    learned.bind("c", CONCEPT)
    if target.exists():
        learned.parse(target, format="turtle")

    added, unknown = 0, []
    for row in read_rows(queue):
        _, wording, answer = (list(row.values()) + ["", "", ""])[:3]
        if not answer:
            continue
        concept = find_concept(taxonomy, answer)
        if concept is None:
            unknown.append(answer)
            continue
        triple = (concept, SKOS.hiddenLabel, Literal(wording))
        if triple not in learned:
            learned.add(triple)
            added += 1
    if added:
        learned.serialize(target, format="turtle")
    return added, unknown
