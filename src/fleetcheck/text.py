"""Turkish text normalisation for fault descriptions.

The stations type in capitals, in lower case, with and without Turkish
letters ("KLİMA", "klıma", "klima"). Folding every spelling to plain ASCII
lower case makes them compare equal.
"""
from __future__ import annotations

import re

# "İ" and "I" must be mapped before lower(), which would otherwise turn
# "İ" into an "i" followed by a combining dot.
_FOLD = str.maketrans("İIıŞşĞğÜüÖöÇçÂâÎîÛû", "iiissgguuooccaaiiuu")
_DATE = re.compile(r"\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b")
_ABBREVIATION = re.compile(r"\b(?:[a-z]\.){2,}[a-z]?")
_SEGMENT_BREAK = re.compile(r"[+/;,\n]|\s-\s")
_TOKEN = re.compile(r"[a-z0-9]+")


def fold(text: str) -> str:
    """Lower-case and strip Turkish diacritics: 'SÜRGÜLÜ KAPI' -> 'surgulu kapi'."""
    return text.translate(_FOLD).lower()


def tokens(text: str) -> list[str]:
    """Folded word tokens of a piece of text."""
    return _TOKEN.findall(fold(text))


def segments(description: str) -> list[list[str]]:
    """Split a description into its separate complaints, each as tokens.

    'LASTİK PATLAK + SAĞ SÜRGÜLÜ KAPI ARIZASI' is two complaints. Dates are
    dropped and dotted abbreviations are joined ('M.H.T.K' -> 'mhtk').
    """
    folded = _DATE.sub(" ", fold(description))
    folded = _ABBREVIATION.sub(lambda m: m.group(0).replace(".", ""), folded)
    parts = (_TOKEN.findall(part) for part in _SEGMENT_BREAK.split(folded))
    return [part for part in parts if part]
