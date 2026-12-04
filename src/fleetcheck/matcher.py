"""Link free-text fault descriptions to concepts of the taxonomy.

Three kinds of evidence, strongest first:

    exact   the word is a label                      "klima"      -> klima
    stem    the word is a label plus a Turkish suffix "frenlerde"  -> fren
    fuzzy   the word is a misspelt label             "elektirik"  -> elektrik

and a fourth, "implied", when the text names only a symptom that belongs to
one component ("patlak" can only be a tyre).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

from rapidfuzz import fuzz
from rdflib import URIRef

from .taxonomy import Label, Taxonomy
from .text import segments

FUZZY_THRESHOLD = 86
MAX_SUFFIX = 7
# Short labels ("far", "cam", "yağ") only accept a known suffix, so that
# "camera" is not read as "cam".
SHORT_SUFFIXES = frozenset(
    "i u a e i si su yi yu lar ler lari leri da de ta te dan den tan ten "
    "in un nin nun li lu inda inde indan inden nda nde".split()
)
SCORES = {"exact": 1.0, "stem": 0.95, "implied": 0.7}


@lru_cache(maxsize=None)
def match_word(word: str, label_word: str) -> tuple[str, float] | None:
    """How well one word of the text matches one word of a label."""
    if word == label_word:
        return "exact", SCORES["exact"]
    if word.startswith(label_word):
        suffix = word[len(label_word):]
        if len(label_word) >= 4 and len(suffix) <= MAX_SUFFIX:
            return "stem", SCORES["stem"]
        if suffix in SHORT_SUFFIXES:
            return "stem", SCORES["stem"]
    if len(label_word) >= 5 and len(word) >= 5:
        score = max(fuzz.ratio(word, label_word), fuzz.ratio(word[: len(label_word)], label_word))
        if score >= FUZZY_THRESHOLD:
            return "fuzzy", round(score / 100, 2)
    return None


@dataclass(frozen=True)
class Mention:
    """A label found at a position of a segment."""

    concept: URIRef
    scheme: str
    start: int
    end: int
    method: str
    score: float


@dataclass
class Complaint:
    """One thing the description says is wrong."""

    component: URIRef
    method: str
    score: float
    symptoms: list[URIRef] = field(default_factory=list)
    locations: list[URIRef] = field(default_factory=list)


class Matcher:
    def __init__(self, taxonomy: Taxonomy) -> None:
        self.taxonomy = taxonomy

    def _match_label(self, words: list[str], at: int, label: Label) -> tuple[str, float] | None:
        if at + len(label.words) > len(words):
            return None
        method, score = "exact", 1.0
        for word, label_word in zip(words[at:], label.words):
            found = match_word(word, label_word)
            if found is None:
                return None
            if found[1] < score:
                method, score = found
        return method, score

    def mentions(self, words: list[str]) -> list[Mention]:
        """Every label in a segment; within a scheme a word is used once.

        Longer labels are tried first ("fren lambası" before "fren"), and among
        labels of one length the stronger evidence wins: an exact "klima" is
        never reported as a fuzzy match of the misspelling "kılima".
        """
        taken: dict[str, set[int]] = {}
        found: list[Mention] = []
        lengths = sorted({len(label.words) for label in self.taxonomy.labels}, reverse=True)
        for length in lengths:
            same_length = [label for label in self.taxonomy.labels if len(label.words) == length]
            for accepted in ("exact", "stem", "fuzzy"):
                for label in same_length:
                    used = taken.setdefault(label.scheme, set())
                    for at in range(len(words) - length + 1):
                        span = range(at, at + length)
                        if used.intersection(span):
                            continue
                        match = self._match_label(words, at, label)
                        if match and match[0] == accepted:
                            used.update(span)
                            found.append(Mention(label.concept, label.scheme, at, span.stop, *match))
        return sorted(found, key=lambda mention: mention.start)

    def complaints(self, description: str) -> tuple[list[Complaint], list[str]]:
        """The complaints of a description, and the segments left unlinked."""
        result: list[Complaint] = []
        unlinked: list[str] = []
        for words in segments(description):
            found = self.mentions(words)
            components = [m for m in found if m.scheme == "components"]
            symptoms = [m for m in found if m.scheme == "symptoms"]
            locations = [m for m in found if m.scheme == "locations"]

            if not components:
                implied = [m for m in symptoms if m.concept in self.taxonomy.implied]
                if not implied:
                    # A dispatch note alone ("çekici ile kademeye çekildi") is not a fault.
                    if not any(m.scheme == "notes" for m in found):
                        unlinked.append(" ".join(words))
                    continue
                component = self.taxonomy.implied[implied[0].concept]
                result.append(
                    Complaint(
                        component,
                        "implied",
                        SCORES["implied"],
                        [m.concept for m in symptoms],
                        [m.concept for m in locations],
                    )
                )
                continue

            # The same component named twice in one segment is one complaint.
            first: dict[URIRef, Mention] = {}
            for mention in components:
                first.setdefault(mention.concept, mention)
            components = list(first.values())
            by_start = {m.start: Complaint(m.concept, m.method, m.score) for m in components}
            # In Turkish the symptom follows its component ("fren balata ikaz")
            # and the location precedes it ("sol arka lastik").
            for symptom in symptoms:
                before = [m for m in components if m.start <= symptom.start]
                owner = before[-1] if before else components[0]
                if symptom.concept not in by_start[owner.start].symptoms:
                    by_start[owner.start].symptoms.append(symptom.concept)
            for location in locations:
                after = [m for m in components if m.start >= location.start]
                owner = after[0] if after else components[-1]
                if location.concept not in by_start[owner.start].locations:
                    by_start[owner.start].locations.append(location.concept)
            result.extend(by_start.values())
        return result, unlinked
