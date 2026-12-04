"""Load the SKOS fault taxonomy and expose its labels to the matcher.

The taxonomy is the single source of the system's vocabulary: Python holds
no word list of its own, it asks the graph with SPARQL.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import SKOS

from .text import tokens

FLEET = Namespace("https://github.com/Aleycode/fleetcheck/ns#")
CONCEPT = Namespace("https://github.com/Aleycode/fleetcheck/concept/")
ONTOLOGY_DIR = Path(__file__).resolve().parents[2] / "ontology"

_LABELS = """
SELECT ?concept ?scheme ?label WHERE {
    ?concept skos:inScheme ?scheme ;
             skos:prefLabel|skos:altLabel|skos:hiddenLabel ?label .
}
"""
_IMPLIED = "SELECT ?symptom ?component WHERE { ?symptom fleet:impliesComponent ?component }"


@dataclass(frozen=True)
class Label:
    """One way of naming a concept, as folded tokens."""

    concept: URIRef
    scheme: str  # "components", "symptoms" or "locations"
    words: tuple[str, ...]


class Taxonomy:
    """The ontology and the fault taxonomy in one graph."""

    def __init__(self, graph: Graph) -> None:
        self.graph = graph
        ns = {"skos": SKOS, "fleet": FLEET}
        self.labels: list[Label] = []
        for concept, scheme, label in graph.query(_LABELS, initNs=ns):
            words = tuple(tokens(str(label)))
            if words:
                self.labels.append(Label(concept, str(scheme).rsplit("/", 1)[-1], words))
        # Longest labels first, so "fren lambası" wins over "fren".
        self.labels.sort(key=lambda label: (-len(label.words), label.words))
        self.implied: dict[URIRef, URIRef] = {
            symptom: component for symptom, component in graph.query(_IMPLIED, initNs=ns)
        }

    @classmethod
    def load(cls, directory: Path = ONTOLOGY_DIR) -> "Taxonomy":
        graph = Graph()
        for path in sorted(directory.glob("*.ttl")):
            graph.parse(path, format="turtle")
        graph.bind("fleet", FLEET)
        graph.bind("c", CONCEPT)
        return cls(graph)

    def pref_label(self, concept: URIRef) -> str:
        return str(self.graph.value(concept, SKOS.prefLabel) or concept)

    def add_hidden_label(self, concept: URIRef, wording: str) -> None:
        """Teach the taxonomy a wording a reviewer has confirmed."""
        from rdflib import Literal

        self.graph.add((concept, SKOS.hiddenLabel, Literal(wording)))
        self.labels.append(Label(concept, "components", tuple(tokens(wording))))
        self.labels.sort(key=lambda label: (-len(label.words), label.words))
