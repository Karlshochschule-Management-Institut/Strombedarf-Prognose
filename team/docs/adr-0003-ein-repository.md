# ADR-0003: Ein Repository oder mehrere?
- **Status:** Angenommen
- **Datum:** 07.12.2026
- **Beteiligte:** dm-error, achabarek 

## Kontext

Bis Tag 44 kommen dazu: Infrastruktur mit Terraform (Tag 12), Pipelines in
GitHub Actions (Tag 13), Kubeflow (Tag 15), Airflow (Tag 18), Feature Store (Tag
21), Serving (ab Tag 26). Wo soll das alles liegen?

## Entscheidung

We choose this approach as one repository (Monorepo) instead of multiple
repositories (Multi-Repo) because all components belong to the same MLOps
project and have dependencies on each other. A single repository simplifies
collaboration, version control, testing, and reproducibility.
```
mlops-project/
├── model/              # Model code and training
├── data/               # Data processing and pipelines
├── infrastructure/     # Terraform and infrastructure configuration
├── pipelines/          # GitHub Actions, Kubeflow, and Airflow
├── feature-store/      # Feature definitions and processing
├── serving/            # Model serving and API
├── tests/              # Automated tests
└── docs/               # Documentation and ADRs
```

## Betrachtete Alternativen

| Option                                                                   | Vorteile                                    | Nachteile                                                |
| ------------------------------------------------------------------------ | ------------------------------------------- | -------------------------------------------------------- |
| Ein Repository mit Ordnern (Monorepo)                                    | Both changes are in the same Git repository | he repository can become large and difficult to maintain |
| Mehrere Repositories, etwa Modell, Infrastruktur, Pipelines (Multi-Repo) | Clear separation of responsibilities        | dependencies must be coordinated across repositories     |

## Konsequenzen

Wer darf was ändern? Wie bleiben Versionen zusammenpassend? Was wäre ein Anlass,
die Entscheidung zu überdenken?
1- Team members of this project can modify the model code, data processing, and
pipelines and review in that matter.
2- Git tracks all components in one repository.
3- if changes in one component frequently interfere with unrelated components.
