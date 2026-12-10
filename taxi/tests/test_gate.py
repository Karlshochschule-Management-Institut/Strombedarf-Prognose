"""Tests für die Regel der Freigabe. Sie brauchen weder Daten noch Modelle."""

from fahrtdauer.gate import MINDESTENS_BESSER, entscheiden


def test_ohne_champion_wird_der_kandidat_freigegeben():
    assert entscheiden(5.2, None)


def test_deutlich_besser_wird_freigegeben():
    assert entscheiden(5.00, 5.10)


def test_nur_ein_bisschen_besser_reicht_nicht():
    # 0,1 % besser liegt im Rauschen des Seeds (Tag 7), gefordert sind 0,5 %
    assert not entscheiden(5.095, 5.10)


def test_genau_an_der_grenze_wird_freigegeben():
    champion = 5.0
    assert entscheiden(champion * (1 - MINDESTENS_BESSER), champion)


def test_schlechter_wird_nicht_freigegeben():
    assert not entscheiden(5.30, 5.10)
