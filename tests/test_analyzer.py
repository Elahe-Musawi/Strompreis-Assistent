from core.analyzer import StrompreisAnalyzer


def _preise(werte):
    return [{"uhrzeit": f"{h:02d}:00", "preis": p} for h, p in enumerate(werte)]


def test_findet_guenstigstes_fenster():
    daten = _preise([30, 25, 10, 12, 40, 5])
    ergebnis = StrompreisAnalyzer().finde_beste_startzeit(daten, 2)
    assert ergebnis == {"start_time": "02:00", "durchschnitt_preis": 11.0}


def test_einzelne_stunde():
    daten = _preise([30, 25, 10, 12, 40, 5])
    ergebnis = StrompreisAnalyzer().finde_beste_startzeit(daten, 1)
    assert ergebnis["start_time"] == "05:00"


def test_laufzeit_laenger_als_daten():
    ergebnis = StrompreisAnalyzer().finde_beste_startzeit(_preise([10, 20]), 3)
    assert "fehler" in ergebnis


def test_leere_daten():
    assert "fehler" in StrompreisAnalyzer().finde_beste_startzeit([], 1)


def test_float_laufzeit_aus_ui():
    # Streamlit liefert die Laufzeit als float (z. B. 2.0)
    daten = _preise([30, 25, 10, 12])
    ergebnis = StrompreisAnalyzer().finde_beste_startzeit(daten, 2.0)
    assert ergebnis["start_time"] == "02:00"
