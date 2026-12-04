from fleetcheck.text import fold, segments


def test_fold_removes_turkish_letters_and_case():
    assert fold("SÜRGÜLÜ KAPI") == "surgulu kapi"
    assert fold("İKAZ ışığı") == "ikaz isigi"


def test_segments_split_on_plus_and_drop_dates():
    assert segments("LASTİK PATLAK + ARKA KISIM HASARI 10.9.2026") == [
        ["lastik", "patlak"], ["arka", "kisim", "hasari"]]


def test_dotted_abbreviation_becomes_one_token():
    assert segments("M.H.T.K KARŞILIKLI TUTANAK")[0][0] == "mhtk"
