# Tag 12 · Selbstlernaufgabe: Schlüssel finden und entfernen

14:30–16:00 · Übungsrepository und dieses Repo ·
[Alle Aufgaben](../../TASKS-DE.md) · [English](../EN/SELBSTLERNAUFGABE.md)

Jede Person einzeln, im Terminal von VS Code. Alle Schlüssel im
Übungsrepository sind erfunden. Diese Aufgabe hat keine Stelle im Code.

**Abweichungen vom Kurs:**

- Das Übungsrepository liegt als
  [`../vorlagen/geheim-uebung.bundle`](../vorlagen/geheim-uebung.bundle) in
  diesem Repo. Klonen Sie es **neben** `mlops-shango` (im Ordner `Kurs`),
  nicht hinein.
- A5.3: `taxi/` und `team/` sind ein Repository. Ein Lauf mit `git` prüft
  beide, `dir` nur `taxi/` (dort liegt Ihre `.env`).
- Podman: unter SELinux an jeden `--mount` noch `,relabel=private`.

## A5.1 · Den Scanner laufen lassen

Im Terminal von VS Code im Ordner `Kurs`:

```bash
git clone -c core.autocrlf=false mlops-shango/taxi/vorlagen/geheim-uebung.bundle geheim-uebung
cd geheim-uebung
git log --oneline
docker run --rm -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e "GIT_CONFIG_VALUE_0=*" --mount "type=bind,src=.,target=/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 git /repo -v
```

`-c core.autocrlf=false`: Git ändert unter Windows die Zeilenenden nicht, sonst
bricht `git filter-repo` in A5.2 ab.

- [ ] `3 commits scanned` und `leaks found: 2`, beide in `.env` im Commit
      `e1348d5`, obwohl die Datei im letzten Commit nicht mehr da ist

## A5.2 · Die Datei aus der Geschichte entfernen

Mit dem Image `taxi-dvc:3` aus dem Mitmachtutorium:

```bash
docker run --rm --mount "type=bind,src=.,target=/work" taxi-dvc:3 git filter-repo --path .env --invert-paths
git log --oneline
```

Danach den Scanner aus A5.1 noch einmal.

- [ ] `2 commits scanned`, `no leaks found`
- [ ] Der letzte Commit hat eine neue Kennung (`7479000` statt `bb3248e`)

## A5.3 · Die eigenen Repositories prüfen

Im Wurzelordner `mlops-shango` denselben Befehl wie in A5.1. Dann nur `taxi/`
mit `dir` statt `git`, der Scanner prüft dann alle Dateien im Ordner, auch
Ihre `.env`:

```bash
docker run --rm --mount "type=bind,src=./taxi,target=/repo" ghcr.io/gitleaks/gitleaks:v8.30.1 dir /repo -v
```

Beim Stand vom 08.12. melden beide `no leaks found`. Findet er etwas: nicht
bereinigen, in der Abgabe beschreiben, was es ist.

**Nur Linux, zum Schluss:** `git filter-repo` lief als root, im Terminal von
VS Code `sudo chown -R $USER ~/Kurs`.

## A5.4 · Fünf Sätze

- Was hätten Sie bei einem echten Schlüssel zusätzlich tun müssen, und in
  welcher Reihenfolge?
- Warum findet der Scanner `kurs-minio-2026` in Ihrer `.env` nicht?

## Abgabe

Jede Person bis 23:59, unter *Aufgaben*.

- [ ] Ausgabe von gitleaks vor und nach dem Bereinigen
- [ ] Ausgaben für `mlops-shango` (mit `git`) und `taxi/` (mit `dir`)
- [ ] Die fünf Sätze
- [ ] KI-Nutzung (wofür, falls ja), ein Satz am Ende
- [ ] Eine Person pro Team zusätzlich: die Abgabe der
      [Gruppenaufgabe](../../team/DE/GRUPPENAUFGABE.md)

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-08</sub>
