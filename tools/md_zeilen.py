# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-01
"""Zeilenlänge in Markdown: Ziel 80 Zeichen, höchstens 120.

    python tools/md_zeilen.py --pruefen [DATEI ...]   meldet Zeilen über 120 (ohne Codeblöcke), Exit 1
    python tools/md_zeilen.py [DATEI ...]             bricht Zeilen über 80 um (Text und Tabellen)

Ohne DATEI: alle Markdown-Dateien, die git kennt. Codeblöcke bleiben unverändert, damit Befehle
kopierbar bleiben. Tabellenzellen werden auf mehrere Zeilen verteilt: Die Folgezeile wiederholt
die Zeile, alle Zellen ohne Fortsetzung bleiben leer.
"""

import os
import re
import subprocess
import sys

ZIEL = 80
MAX = 120

LISTE = re.compile(r"^(\s*)([-*+] \[[ xX]\] |[-*+] |\d+[.)] |>\s?)")
HTML = re.compile(r"<(?:!--|/?(?:sub|sup|details|summary|img|br|div|p)\b)")
BLOCKANFANG = re.compile(r"^(\d+[.)]|[-*+]|#{1,6}|>|=+|-+|\|.*|<.*)$")


def woerter(text):
    """Teilt an Leerzeichen, hält Code, Links und Hervorhebungen zusammen."""
    teile, puffer = [], []
    for wort in text.split(" "):
        if wort == "" and not puffer:
            continue
        puffer.append(wort)
        stueck = " ".join(puffer)
        offen = (
            stueck.count("`") % 2
            or len(re.findall(r"\*\*", stueck)) % 2
            or stueck.count("[") > stueck.count("]")
            or ("](" in stueck and stueck.count("(") > stueck.count(")"))
        )
        if not offen:
            teile.append(stueck)
            puffer = []
    if puffer:
        teile.append(" ".join(puffer))
    return teile


def umbrechen(text, breite, folge_ok=True):
    """Gierig umbrechen; keine Folgezeile beginnt mit Markdown-Syntax."""
    zeilen, aktuell = [], ""
    for wort in woerter(text):
        if not aktuell:
            aktuell = wort
        elif len(aktuell) + 1 + len(wort) <= breite:
            aktuell += " " + wort
        elif folge_ok and BLOCKANFANG.match(wort):
            aktuell += " " + wort
        else:
            zeilen.append(aktuell)
            aktuell = wort
    zeilen.append(aktuell)
    return zeilen


def textzeile(zeile):
    m = LISTE.match(zeile)
    if m:
        erste = m.group(0)
        folge = erste if m.group(2).startswith(">") else m.group(1) + " " * len(m.group(2))
    else:
        erste = folge = re.match(r"^\s*", zeile).group(0)
    rest = zeile[len(erste) :]
    ende = "  " if zeile.endswith("  ") else ""
    stuecke = umbrechen(rest.strip(), ZIEL - len(folge))
    # erste Zeile mit eigenem Präfix nachrechnen
    if len(erste) > len(folge) and len(erste) + len(stuecke[0]) > ZIEL and " " in stuecke[0]:
        stuecke = umbrechen(rest.strip(), ZIEL - len(erste))
    aus = [erste + stuecke[0]] + [folge + s for s in stuecke[1:]]
    aus[-1] += ende
    return aus


def zellen(zeile):
    inhalt = zeile.strip()[1:-1] if zeile.strip().endswith("|") else zeile.strip()[1:]
    teile, aktuell, code = [], "", False
    i = 0
    while i < len(inhalt):
        c = inhalt[i]
        if c == "\\" and i + 1 < len(inhalt):
            aktuell += inhalt[i : i + 2]
            i += 2
            continue
        if c == "`":
            code = not code
        if c == "|" and not code:
            teile.append(aktuell.strip())
            aktuell = ""
        else:
            aktuell += c
        i += 1
    teile.append(aktuell.strip())
    return teile


def tabellenzeile(werte):
    return "|" + "|".join(f" {w} " if w else " " for w in werte) + "|"


def breiten(laengen, platz):
    """Platz auf Spalten verteilen: kurze behalten ihre Länge, lange teilen sich den Rest."""
    breite = [0] * len(laengen)
    offen = sorted(range(len(laengen)), key=lambda i: laengen[i])
    while offen:
        anteil = platz // len(offen)
        i = offen[0]
        if laengen[i] <= anteil:
            breite[i] = laengen[i]
            platz -= laengen[i]
            offen.pop(0)
        else:
            for j in offen:
                breite[j] = max(anteil, 8)
            break
    return breite


def tabellenzeilen(zeile):
    werte = zellen(zeile)
    hat_br = any(re.search(r"<br\s*/?>", w) for w in werte)
    if len(zeile) <= ZIEL and not hat_br:
        return [zeile]
    segmente = [[s.strip() for s in re.split(r"\s*<br\s*/?>\s*", w)] for w in werte]
    platz = ZIEL - (3 * len(werte) + 1)
    laengen = [max(len(s) for s in seg) for seg in segmente]
    if sum(laengen) <= platz:
        breite = laengen
    else:
        breite = breiten([len(" ".join(seg)) for seg in segmente], platz)
    spalten = []
    for seg, b in zip(segmente, breite):
        teile = []
        for s in seg:
            teile += umbrechen(s, max(b, 1), folge_ok=False) if s else [""]
        spalten.append(teile)
    hoehe = max(len(t) for t in spalten)
    return [tabellenzeile([t[k] if k < len(t) else "" for t in spalten]) for k in range(hoehe)]


def formatieren(text):
    aus, code, tabelle = [], False, 0
    for zeile in text.split("\n"):
        stripped = zeile.lstrip()
        if stripped.startswith(("```", "~~~")):
            code = not code
            aus.append(zeile)
            continue
        if code or len(zeile) <= ZIEL and "<br" not in zeile:
            tabelle = tabelle + 1 if stripped.startswith("|") else 0
            aus.append(zeile)
            continue
        if stripped.startswith("|"):
            tabelle += 1
            # Kopfzeile (1) und Trennzeile (2) bleiben, sonst wäre die Fortsetzung eine Datenzeile
            aus += [zeile] if tabelle <= 2 else tabellenzeilen(zeile)
            continue
        tabelle = 0
        if stripped.startswith("#") or HTML.match(stripped):
            aus.append(zeile)
            continue
        aus += textzeile(zeile)
    return "\n".join(aus)


def zu_lang(text):
    code = False
    for nr, zeile in enumerate(text.split("\n"), 1):
        if zeile.lstrip().startswith(("```", "~~~")):
            code = not code
        elif not code and len(zeile) > MAX:
            yield nr, len(zeile)


def dateien(argumente):
    if argumente:
        return argumente
    try:
        aus = subprocess.run(["git", "ls-files", "*.md"], capture_output=True, text=True, check=True).stdout
        return aus.splitlines()
    except (OSError, subprocess.CalledProcessError):
        # ohne git (z. B. im CI-Image python:3.14-slim): Ordner durchsuchen
        liste = []
        for ordner, unter, namen in os.walk("."):
            unter[:] = [u for u in unter if not u.startswith(".") and u != "node_modules"]
            liste += [os.path.join(ordner, n)[2:] for n in namen if n.endswith(".md")]
        return sorted(liste)


def main(argv):
    pruefen = "--pruefen" in argv
    liste = dateien([a for a in argv if a != "--pruefen"])
    fehler = 0
    for pfad in liste:
        with open(pfad, encoding="utf-8") as f:
            text = f.read()
        if pruefen:
            for nr, n in zu_lang(text):
                print(f"{pfad}:{nr}: {n} Zeichen (höchstens {MAX})")
                fehler += 1
        else:
            neu = formatieren(text)
            if neu != text:
                with open(pfad, "w", encoding="utf-8") as f:
                    f.write(neu)
                print(f"umgebrochen: {pfad}")
    if pruefen:
        print(f"{len(liste)} Markdown-Dateien, {fehler} Zeilen über {MAX} Zeichen.")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
