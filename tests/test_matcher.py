import pytest

from fleetcheck.taxonomy import CONCEPT as C


def read(matcher, text):
    complaints, unlinked = matcher.complaints(text)
    return {c.component: c for c in complaints}, unlinked


def test_component_symptom_and_location(matcher):
    found, unlinked = read(matcher, "SOL ARKA LASTİKTE ÇİVİ VAR")
    tyre = found[C.Lastik]
    assert tyre.symptoms == [C.Patlak]
    assert set(tyre.locations) == {C.Sol, C.Arka}
    assert tyre.method == "stem" and not unlinked


def test_longest_label_wins(matcher):
    found, _ = read(matcher, "3. FREN LAMBASI ARIZASI")
    assert C.StopLambasi in found and C.Fren not in found


@pytest.mark.parametrize("text, concept", [
    ("ELEKTİRİK ARIZASI", C.Elektrik),      # misspelling in the taxonomy
    ("DREKSİYON DEFORME", C.Direksiyon),    # misspelling found by fuzzy matching
    ("VEBASTO ARIZASI", C.Webasto),
    ("frenlerde ses var", C.Fren),          # Turkish suffix
])
def test_spelling_variants_reach_the_same_concept(matcher, text, concept):
    found, _ = read(matcher, text)
    assert concept in found


def test_exact_match_is_not_reported_as_fuzzy(matcher):
    found, _ = read(matcher, "ön klima arızası")
    assert found[C.Klima].method == "exact"


def test_symptom_alone_implies_its_component(matcher):
    found, _ = read(matcher, "PATLAK")
    assert found[C.Lastik].method == "implied"


def test_short_label_does_not_swallow_longer_words(matcher):
    found, _ = read(matcher, "GERİ GÖRÜŞ CAMERASI FLU")
    assert C.Cam not in found and C.Multimedya in found


def test_stalling_is_not_a_stop_lamp(matcher):
    found, _ = read(matcher, "SEYİR HALİNDE STOP ETTİ")
    assert C.Calistirma in found and C.StopLambasi not in found


def test_several_complaints_in_one_description(matcher):
    found, _ = read(matcher, "LASTİK PATLAK +SAĞ SÜRGÜLÜ KAPI ARIZASI")
    assert set(found) == {C.Lastik, C.SurguluKapi}
    assert found[C.SurguluKapi].locations == [C.Sag]


def test_unknown_wording_goes_to_the_review_queue(matcher):
    found, unlinked = read(matcher, "genel kontrol")
    assert not found and unlinked == ["genel kontrol"]


def test_dispatch_note_is_neither_fault_nor_unlinked(matcher):
    found, unlinked = read(matcher, "ÇEKİCİ İLE KADEMEYE ÇEKİLDİ")
    assert not found and not unlinked


def test_taxonomy_learns_a_confirmed_wording(ontology_dir):
    from fleetcheck.matcher import Matcher
    from fleetcheck.taxonomy import Taxonomy

    fresh = Taxonomy.load(ontology_dir)
    assert not Matcher(fresh).complaints("kedi gözü yanmıyor")[0]
    fresh.add_hidden_label(C.StopLambasi, "kedi gözü")
    assert Matcher(fresh).complaints("kedi gözü yanmıyor")[0][0].component == C.StopLambasi


# Wrong links found when 100 sampled links were judged against the notes.
@pytest.mark.parametrize("text, wrong, right", [
    ("ÖN ÜST TEPE ANTEN ÇEVRESİNDE ÇÜRÜME", C.TepeSiren, None),
    ("ARAÇ SOLA ÇEKİYOR", C.MotorSistemi, C.YuruyenAksam),
    ("SAĞ ARKA TEKERDE YAĞ KAÇAĞI", C.MotorYagi, C.Aks),
    ("SAĞ YAN KAPI SÜRGÜLÜ CAMI", C.Kapi, C.Cam),
    # found when the chronic findings were read against their records
    ("SÜRGÜLÜ KAPI ÇAKARI YANMIYOR", C.SurguluKapi, C.Cakar),
    ("KAYGAN ZEMİN İKAZ", C.Zemin, C.AbsEsp),
    ("SİLECEKLER LASTİKLERİ DEFORME", C.Lastik, C.Silecek),
    ("STOP EDERKEN ALTTAN SES GELİYOR", C.StopLambasi, C.Calistirma),
    ("DOKTOR KOLTUĞU EMNİYET KEMER SOKETİ KIRIK", C.Tesisat, C.EmniyetKemeri),
])
def test_false_links_found_by_judging(matcher, text, wrong, right):
    found, _ = read(matcher, text)
    assert wrong not in found
    if right is not None:
        assert right in found


def test_biyomedikal_names_a_unit_not_a_fault(matcher):
    found, unlinked = read(matcher, "ARAÇ BİYOMEDİKALDE")
    assert not found and not unlinked


def test_mayk_is_a_micro_switch(matcher):
    found, _ = read(matcher, "MAYK ARIZASI")
    assert C.Tesisat in found and C.Anons not in found


def test_tepe_lamp_is_still_the_roof_light(matcher):
    found, _ = read(matcher, "ARKA ÜST TEPE LAMBASI YANMIYOR")
    assert C.TepeSiren in found
