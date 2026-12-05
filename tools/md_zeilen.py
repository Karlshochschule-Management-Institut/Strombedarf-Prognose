# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-01, updated 2026-12-05
"""Zeilenlänge in Markdown: Text mit Ziel 80 Zeichen, höchstens 120; Tabellen ausgerichtet.

    python tools/md_zeilen.py --pruefen [DATEI ...]   meldet Textzeilen über 120 (ohne Codeblöcke), Exit 1
    python tools/md_zeilen.py [DATEI ...]             bricht Text über 80 um, richtet Tabellen aus

Ohne DATEI: alle Markdown-Dateien, die git kennt (ohne symbolische Links). Codeblöcke bleiben
unverändert, damit Befehle kopierbar bleiben. Tabellen: alle | stehen übereinander, eine Zeile pro
Eintrag. 120 Zeichen sind für Tabellen nur eine Empfehlung (Hinweis, kein Fehler).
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


TRENNER = re.compile(r"^:?-+:?$")


def trennzelle(zelle, breite):
    links, rechts = zelle.startswith(":"), zelle.endswith(":") and len(zelle) > 1
    return (":" if links else "") + "-" * (breite - links - rechts) + (":" if rechts else "")


def tabelle_ausrichten(zeilen):
    """Richtet eine Tabelle aus: alle | stehen übereinander.

    Fortsetzungszeilen aus dem alten Umbruch (erste Zelle leer) hängen wieder an der Zeile davor.
    """
    einzug = re.match(r"^\s*", zeilen[0]).group(0)
    reihen = [zellen(z) for z in zeilen]
    trenner = next((i for i, r in enumerate(reihen) if all(TRENNER.match(c) for c in r if c)), None)
    if trenner != 1:
        return zeilen  # keine Markdown-Tabelle mit Kopf und Trennzeile: nicht anfassen
    daten = []
    for r in reihen[2:]:
        if daten and r and r[0] == "" and any(r[1:]):
            vorher = daten[-1]
            vorher += [""] * (len(r) - len(vorher))
            daten[-1] = [f"{a} {b}".strip() for a, b in zip(vorher, r)]
        else:
            daten.append(r)
    spalten = max(len(r) for r in [reihen[0], reihen[1]] + daten)
    alle = [r + [""] * (spalten - len(r)) for r in [reihen[0]] + daten]
    trennzeile = reihen[1] + ["---"] * (spalten - len(reihen[1]))
    breite = [max(3, *(len(r[k]) for r in alle)) for k in range(spalten)]

    def zeile(werte):
        return einzug + "| " + " | ".join(w.ljust(b) for w, b in zip(werte, breite)) + " |"

    kopf = zeile(alle[0])
    trenn = einzug + "| " + " | ".join(trennzelle(c or "---", b) for c, b in zip(trennzeile, breite)) + " |"
    return [kopf, trenn] + [zeile(r) for r in alle[1:]]


def formatieren(text):
    aus, code, tabelle = [], False, []
    for zeile in text.split("\n") + [None]:
        stripped = zeile.lstrip() if zeile is not None else ""
        if not code and zeile is not None and stripped.startswith("|"):
            tabelle.append(zeile)
            continue
        if tabelle:
            aus += tabelle_ausrichten(tabelle)
            tabelle = []
        if zeile is None:
            break
        if stripped.startswith(("```", "~~~")):
            code = not code
            aus.append(zeile)
            continue
        if code or len(zeile) <= ZIEL and "<br" not in zeile:
            aus.append(zeile)
            continue
        if stripped.startswith("#") or HTML.match(stripped):
            aus.append(zeile)
            continue
        aus += textzeile(zeile)
    return "\n".join(aus)


def zu_lang(text):
    """Zeilen über MAX, ohne Codeblöcke. Tabellenzeilen kommen mit tabelle=True (nur Empfehlung)."""
    code = False
    for nr, zeile in enumerate(text.split("\n"), 1):
        if zeile.lstrip().startswith(("```", "~~~")):
            code = not code
        elif not code and len(zeile) > MAX:
            yield nr, len(zeile), zeile.lstrip().startswith("|")


def dateien(argumente):
    if argumente:
        return argumente
    try:
        aus = subprocess.run(["git", "ls-files", "*.md"], capture_output=True, text=True, check=True).stdout
        return [d for d in aus.splitlines() if not os.path.islink(d)]
    except (OSError, subprocess.CalledProcessError):
        # ohne git (z. B. im CI-Image python:3.14-slim): Ordner durchsuchen
        liste = []
        for ordner, unter, namen in os.walk("."):
            unter[:] = [u for u in unter if not u.startswith(".") and u != "node_modules"]
            liste += [os.path.join(ordner, n)[2:] for n in namen if n.endswith(".md")]
            liste = [d for d in liste if not os.path.islink(d)]
        return sorted(liste)


def main(argv):
    pruefen = "--pruefen" in argv
    liste = dateien([a for a in argv if a != "--pruefen"])
    fehler = hinweise = 0
    for pfad in liste:
        with open(pfad, encoding="utf-8") as f:
            text = f.read()
        if pruefen:
            for nr, n, ist_tabelle in zu_lang(text):
                if ist_tabelle:
                    hinweise += 1
                    continue
                print(f"{pfad}:{nr}: {n} Zeichen (höchstens {MAX})")
                fehler += 1
        else:
            neu = formatieren(text)
            if neu != text:
                with open(pfad, "w", encoding="utf-8") as f:
                    f.write(neu)
                print(f"formatiert: {pfad}")
    if pruefen:
        print(f"{len(liste)} Markdown-Dateien, {fehler} Zeilen über {MAX} Zeichen.")
        if hinweise:
            print(f"Hinweis: {hinweise} Tabellenzeilen über {MAX} Zeichen (Empfehlung, kein Fehler).")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
