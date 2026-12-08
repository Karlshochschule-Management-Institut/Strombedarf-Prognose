# ADR-0003: Ein Repository oder mehrere?

- **Status:** Vorgeschlagen | Angenommen
- **Datum:**
- **Beteiligte:**

## Kontext

Bis Tag 44 kommen dazu: Infrastruktur mit Terraform (Tag 12), Pipelines in
GitHub Actions (Tag 13), Kubeflow (Tag 15), Airflow (Tag 18), Feature Store (Tag
21), Serving (ab Tag 26). Wo soll das alles liegen?

## Entscheidung

Wir legen ... in ... ab, weil ...

## Betrachtete Alternativen

| Option                                                                   | Vorteile | Nachteile |
| ------------------------------------------------------------------------ | -------- | --------- |
| Ein Repository mit Ordnern (Monorepo)                                    |          |           |
| Mehrere Repositories, etwa Modell, Infrastruktur, Pipelines (Multi-Repo) |          |           |

## Konsequenzen

Wer darf was ändern? Wie bleiben Versionen zusammenpassend? Was wäre ein Anlass,
die Entscheidung zu überdenken?
