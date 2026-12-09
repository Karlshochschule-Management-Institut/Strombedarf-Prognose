# Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-09
"""Tests für fahrtdauer/repository.py: den Git-Commit mit pygit2 lesen.

Jeder Test baut sich ein eigenes kleines Git-Repository in tmp_path, unabhängig vom Repo,
in dem die Tests laufen. Kein git-Programm nötig, pygit2 bringt libgit2 mit.
"""

import pygit2
import pytest

from fahrtdauer.repository import get_last_commit


def commit_anlegen(ordner, text):
    """Legt eine Datei an und committet sie. Gibt die Kennung des Commits zurück."""
    repo = pygit2.Repository(str(ordner)) if (ordner / ".git").exists() else pygit2.init_repository(str(ordner))
    (ordner / "notiz.txt").write_text(text, encoding="utf-8")
    repo.index.add("notiz.txt")
    repo.index.write()
    baum = repo.index.write_tree()
    person = pygit2.Signature("Test", "test@example.invalid")
    eltern = [] if repo.head_is_unborn else [repo.head.target]
    return str(repo.create_commit("HEAD", person, person, text, baum, eltern))


@pytest.fixture
def repo(tmp_path):
    ordner = tmp_path / "repo"
    ordner.mkdir()
    return ordner


def test_liest_den_letzten_commit(repo, monkeypatch):
    commit_anlegen(repo, "erster")
    zweiter = commit_anlegen(repo, "zweiter")
    monkeypatch.chdir(repo)
    assert get_last_commit() == zweiter
    assert len(zweiter) == 40  # volle SHA-1, wie git rev-parse HEAD


def test_sucht_nach_oben_wie_im_container(repo, monkeypatch):
    # Im Container ist /work das Repository, gearbeitet wird in /work/taxi
    commit = commit_anlegen(repo, "erster")
    (repo / "taxi").mkdir()
    monkeypatch.chdir(repo / "taxi")
    assert get_last_commit() == commit


# Die beiden folgenden Tests beschreiben das gewünschte Verhalten. Heute bricht
# get_last_commit() ab, und damit die ganze Pipeline: sie läuft im Trainings-Image
# (taxi/Dockerfile, Ordner /app) ohne .git. strict=True: Wird der Fehler behoben,
# schlagen die Tests an, dann das Kennzeichen xfail entfernen.
KEIN_GIT = pytest.mark.xfail(strict=True, raises=pygit2.GitError, reason="get_last_commit fängt GitError nicht ab")


@KEIN_GIT
def test_ohne_repository_unbekannt(tmp_path, monkeypatch):
    # So im Trainings-Image: /app hat kein .git
    monkeypatch.chdir(tmp_path)
    assert get_last_commit() == "unbekannt"


@KEIN_GIT
def test_repository_ohne_commit_unbekannt(repo, monkeypatch):
    pygit2.init_repository(str(repo))
    monkeypatch.chdir(repo)
    assert get_last_commit() == "unbekannt"
