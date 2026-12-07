import shutil
from pathlib import Path

import pytest

from fleetcheck.matcher import Matcher
from fleetcheck.taxonomy import ONTOLOGY_DIR, Taxonomy


TRACKED = ("fleet.ttl", "faults.ttl")


@pytest.fixture(scope="session")
def ontology_dir(tmp_path_factory) -> Path:
    """Only the taxonomy files of the repository: labels a developer added on
    their own computer (local.ttl, learned.ttl) must not change a test."""
    directory = tmp_path_factory.mktemp("ontology")
    for name in TRACKED:
        shutil.copy(ONTOLOGY_DIR / name, directory / name)
    return directory


@pytest.fixture(scope="session")
def taxonomy(ontology_dir) -> Taxonomy:
    return Taxonomy.load(ontology_dir)


@pytest.fixture(scope="session")
def matcher(taxonomy: Taxonomy) -> Matcher:
    return Matcher(taxonomy)


def row(no, plate, km, text, date, status="Görev Tamamlandı", brand="FORD"):
    """One synthetic export row; no real plate or record is used in the tests."""
    return {"No": str(no), "Plaka": plate, "KM": str(km), "Marka": brand,
            "Açıklama": text, "Arıza Tarihi": date, "Son Durum": status}
