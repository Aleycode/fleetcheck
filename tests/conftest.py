import pytest

from fleetcheck.matcher import Matcher
from fleetcheck.taxonomy import Taxonomy


@pytest.fixture(scope="session")
def taxonomy() -> Taxonomy:
    return Taxonomy.load()


@pytest.fixture(scope="session")
def matcher(taxonomy: Taxonomy) -> Matcher:
    return Matcher(taxonomy)


def row(no, plate, km, text, date, status="Görev Tamamlandı", brand="FORD"):
    """One synthetic export row; no real plate or record is used in the tests."""
    return {"No": str(no), "Plaka": plate, "KM": str(km), "Marka": brand,
            "Açıklama": text, "Arıza Tarihi": date, "Son Durum": status}
