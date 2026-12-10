# tools/

Hilfen für Pflege und CI des Repos / helpers for maintaining the repo.

| Datei / file     | Zweck / purpose                                                                                                                                                                                                                      |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `Dockerfile`     | Prüf-Image `shango-tools`: Python 3.14, Git, uv, just. Führt `ci/check.sh` und alle `just`-Befehle aus, ohne dass etwas lokal installiert sein muss / check image: runs `ci/check.sh` and every `just` recipe without local installs |
| `md_zeilen.py`   | Markdown auf 80 Zeichen umbrechen, höchstens 120 prüfen (`just fmt`, `ci/check.sh markdown`) / wrap Markdown to 80, check max. 120                                                                                                   |
| `rebase_alle.sh` | Alle lokalen Branches auf `upstream/main` rebasen, Konflikte überspringen (`just rebase-alle`) / rebase all local branches onto `upstream/main`, skip conflicts                                                                      |

## Prüf-Image bauen / build the check image

Im Wurzelordner des Repos / in the repo root:

```bash
docker build -t shango-tools:1 -f tools/Dockerfile tools
```

Podman: `podman build …` gleich / the same.

## Benutzen / use

Das Repo wird nach `/repo` eingehängt, der uv-Cache in ein Volume, damit
Pakete nur einmal geladen werden. / The repo is mounted at `/repo`, the uv
cache in a volume so packages are downloaded once.

```bash
docker run --rm -v .:/repo -v shango-cache:/cache shango-tools:1
```

Ohne Befehl laufen alle Prüfungen wie in der CI (`ci/check.sh all`). Mit Befehl
ein einzelner Schritt: / Without a command all CI checks run; with a command,
a single step:

```bash
docker run --rm -v .:/repo -v shango-cache:/cache shango-tools:1 just fmt
docker run --rm -v .:/repo -v shango-cache:/cache shango-tools:1 just test
docker run --rm -v .:/repo -v shango-cache:/cache shango-tools:1 bash ci/check.sh lint
docker run --rm -it -v .:/repo -v shango-cache:/cache shango-tools:1 bash
```

Linux mit SELinux (Fedora): `-v .:/repo:Z`. Mit Podman ohne root gehören neue
Dateien (etwa nach `just fmt`) Ihnen; mit Docker unter Linux root, dann
`sudo chown -R $USER .`. / On Linux with SELinux add `:Z`; with Docker on
Linux new files belong to root.

Die `.venv` liegt im Container (`/opt/venv`), nicht im Repo; eine lokale
`.venv` aus `just setup` bleibt unberührt. / The `.venv` lives in the
container, a local `.venv` from `just setup` is left alone.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-04</sub>
