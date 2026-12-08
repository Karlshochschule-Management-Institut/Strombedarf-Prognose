# ADR-0002: Branching-Strategie für unser Team-Repository

- **Status:** Angenommen
- **Datum:** 2026-12-08
- **Beteiligte:** Achabarek, dm-error
---

## Kontext

Wir sind ein kleines Team aus zwei Personen. Zeitweise ist niemand für ein
Pull-Request-Review verfügbar. Wir ändern den Code täglich und wollen
Deployments so sicher wie möglich machen.

---

## Entscheidung

Wir nutzen eine Abwandlung von **GitHub Flow**, weil unser Team klein ist und
wir häufig kleine Änderungen machen. Unsere Abwandlung: **Rebase statt Merge**
(`git pull --rebase`).

**Branch-Namen:** Branches spiegeln den Pfad der geänderten Datei wider, z. B.
`vorlage/readme`. Falls das nicht möglich ist, beschreiben sie die Änderung, z.
B. `fix/data-validation`.

**Lebensdauer:** Branches sind kurzlebig und werden nach dem Rebase gelöscht.

**Review:** Wenn möglich, holen wir die Freigabe des anderen Teammitglieds ein.
Der Reviewer prüft vor allem große, umfangreiche Änderungen.

**Releases:** Wir verwenden Semantic Versioning (2.0.0).

**Aufräumen:** Veraltete Branches werden bei Bedarf gelöscht.

---

## Betrachtete Alternativen

| Option                  | Vorteile                             | Nachteile                  |
| ----------------------- | ------------------------------------ | -------------------------- |
| GitHub Flow             | Einfach, schnell                     | Erfordert Disziplin        |
| Git Flow                | Strukturierte Releases               | Komplexer                  |
| Trunk-based Development | Einfachere Isolation großer Features | Integration erfolgt später |

---

## Konsequenzen

**Einfacher:** Versionierung. Fehler werden früh erkannt.

**Schwieriger:** Pull Requests brauchen mindestens eine Freigabe.

**Prüfen an Tag 13** (Einführung der GitHub-Actions-Pipeline): offen
