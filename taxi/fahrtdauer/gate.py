"""Freigabe-Prüfung in GitHub Actions: Kandidat und champion auf demselben neuen Monat vergleichen.

Aufruf: python -m fahrtdauer.gate --kandidat kandidat --champion champion --monat 2024-03

champion ist das Modell aus dem neuesten Release auf GitHub (Latest). Gibt es noch keins,
wird der Kandidat der erste champion. Wie an Tag 8 kennen beide Modelle den Prüfmonat nicht.
Ist der Prüfmonat nicht neuer als ein Trainingsmonat, bricht die Prüfung gleich ab.
Bestanden: Exitcode 0 und pruefung.json im Ordner des Kandidaten. Sonst Exitcode 1, der Job wird rot.
"""

import argparse
import json
import os
import pickle
import sys

from fahrtdauer.daten import bereinigen, laden
from fahrtdauer.merkmale import merkmale
from fahrtdauer.training import rmse

# Dasselbe Kriterium wie an Tag 8: mindestens 0,5 % besser als der champion
MINDESTENS_BESSER = 0.005


def entscheiden(kandidat_rmse, champion_rmse):
    """True, wenn der Kandidat freigegeben werden darf. champion_rmse None heißt: noch kein champion."""
    if champion_rmse is None:
        return True
    return kandidat_rmse <= champion_rmse * (1 - MINDESTENS_BESSER)


def laden_modell(ordner):
    """Lädt modell.pkl und modell.json aus einem Ordner. Fehlt der Ordner oder das Modell: None."""
    pfad = os.path.join(ordner, "modell.pkl")
    if not os.path.exists(pfad):
        return None, None
    with open(pfad, "rb") as f:
        modell = pickle.load(f)
    with open(os.path.join(ordner, "modell.json"), encoding="utf-8") as f:
        return modell, json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Vergleicht Kandidat und champion auf einem neuen Monat.")
    parser.add_argument("--kandidat", default="kandidat", help="Ordner mit dem neuen Modell")
    parser.add_argument("--champion", default="champion", help="Ordner mit dem Modell aus dem letzten Release")
    parser.add_argument("--monat", required=True, help="Prüfmonat, zum Beispiel 2024-03")
    args = parser.parse_args()

    kandidat, kandidat_meta = laden_modell(args.kandidat)
    champion, champion_meta = laden_modell(args.champion)
    # Der Prüfmonat muss neuer sein als beide Trainingsmonate, sonst kennt ein Modell die Prüfdaten
    for meta in (kandidat_meta, champion_meta):
        if meta is not None and meta["daten"]["monat"] >= args.monat:
            sys.exit(f"Prüfmonat {args.monat} ist nicht neuer als der Trainingsmonat {meta['daten']['monat']}.")
    df, _datenstand = laden(args.monat)
    df = bereinigen(df)
    X = merkmale(df)
    y = df["duration"].values
    print(f"Prüfdaten {args.monat}: {len(y)} Fahrten")

    kandidat_rmse = rmse(kandidat, X, y)
    champion_rmse = rmse(champion, X, y) if champion is not None else None
    bestanden = entscheiden(kandidat_rmse, champion_rmse)

    zeilen = [
        f"| Kandidat | Daten {kandidat_meta['daten']['monat']}, Lauf {kandidat_meta['lauf_nummer']} | {kandidat_rmse:.4f} |"
    ]
    if champion is None:
        print("Noch kein champion. Der Kandidat wird der erste.")
        zeilen.append("| champion | noch keiner | |")
    else:
        print(
            f"champion  Daten {champion_meta['daten']['monat']}, Lauf {champion_meta['lauf_nummer']}: RMSE {champion_rmse:.4f} Minuten"
        )
        zeilen.append(
            f"| champion | Daten {champion_meta['daten']['monat']}, Lauf {champion_meta['lauf_nummer']} | {champion_rmse:.4f} |"
        )
        print(f"Kriterium: Kandidat höchstens {champion_rmse * (1 - MINDESTENS_BESSER):.4f} Minuten")
    print(
        f"Kandidat  Daten {kandidat_meta['daten']['monat']}, Lauf {kandidat_meta['lauf_nummer']}: RMSE {kandidat_rmse:.4f} Minuten"
    )
    ergebnis = "bestanden" if bestanden else "nicht bestanden"
    print(f"Ergebnis: {ergebnis}")

    # In GitHub Actions: eine Tabelle oben auf der Seite des Laufs
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(
                f"### Freigabe-Prüfung auf {args.monat}: {ergebnis}\n\n| Modell | Herkunft | RMSE in Minuten |\n| --- | --- | --- |\n"
            )
            f.write("\n".join(zeilen) + "\n")
    if not bestanden:
        sys.exit(1)
    pruefung = {
        "monat": args.monat,
        "kandidat_rmse": round(kandidat_rmse, 4),
        "champion_rmse": None if champion_rmse is None else round(champion_rmse, 4),
        "ergebnis": ergebnis,
    }
    with open(os.path.join(args.kandidat, "pruefung.json"), "w", encoding="utf-8") as f:
        json.dump(pruefung, f, indent=2)


if __name__ == "__main__":
    main()
