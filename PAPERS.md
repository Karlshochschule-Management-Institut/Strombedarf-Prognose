# Weiterlesen

Quellen zu den Kurstagen, jede nur einmal, beim Tag ihres ersten Auftretens.
Titel und Jahr vor dem Zitieren im Original prüfen; Links ändern sich, darum
stehen hier Titel, über die man das Original findet.

## Paper

### Tag 01 · MLOps-Grundlagen

- Sculley et al. (2015): *Hidden Technical Debt in Machine Learning Systems*,
  NeurIPS 28. Technische Schulden in ML, Pflichtlektüre (Abschnitte 1–3).
- Kreuzberger, Kühl, Hirschl (2023): *Machine Learning Operations (MLOps):
  Overview, Definition, and Architecture*, IEEE Access 11. MLOps-Begriff,
  Rollen und Komponenten.
- Paleyes, Urma, Lawrence (2022): *Challenges in Deploying Machine Learning: A
  Survey of Case Studies*, ACM Computing Surveys 55(6). Deployment in der
  Praxis.

### Tag 02 · Daten und Leakage

- Kaufman, Rosset, Perlich, Stitelman (2012): *Leakage in Data Mining:
  Formulation, Detection, and Avoidance*, ACM TKDD 6(4).
- Kapoor, Narayanan (2023): *Leakage and the Reproducibility Crisis in
  Machine-Learning-Based Science*, Patterns 4(9).

### Tag 03 · ML-Workflow

- Amershi et al. (2019): *Software Engineering for Machine Learning: A Case
  Study*, ICSE-SEIP.

### Tag 04 · Container

- Boettiger (2015): *An Introduction to Docker for Reproducible Research*, ACM
  SIGOPS Operating Systems Review 49(1).
- Saxena, Goebel, Simon, Eklund (2008): *Damage Propagation Modeling for
  Aircraft Engine Run-to-Failure Simulation*, PHM08. Datensatz Predictive
  Maintenance (auch Tag 05).

### Tag 05 · Reproduzierbarkeit und Dokumentation

- Breck, Cai, Nielsen, Salib, Sculley (2017): *The ML Test Score: A Rubric for
  ML Production Readiness and Technical Debt Reduction*, IEEE Big Data.
  Produktionsreife, Checkliste.
- Mitchell et al. (2019): *Model Cards for Model Reporting*, FAT\*. Was in eine
  Modell-README gehört.
- Gebru et al. (2021): *Datasheets for Datasets*, Communications of the ACM
  64(12). Daten-Dokumentation.
- Pineau et al. (2021): *Improving Reproducibility in Machine Learning
  Research*, JMLR 22. Reproduzierbarkeits-Checkliste.

### Tag 06 · Experiment Tracking

- Zaharia et al. (2018): *Accelerating the Machine Learning Lifecycle with
  MLflow*, IEEE Data Engineering Bulletin 41(4). Ziele und Aufbau von MLflow.
- Vartak et al. (2016): *ModelDB: A System for Machine Learning Model
  Management*, HILDA-Workshop (SIGMOD). Experiment Tracking vor MLflow.
- Schelter et al. (2017): *Automatically Tracking Metadata and Provenance of
  Machine Learning Experiments*, Workshop on ML Systems (NIPS). Welche
  Metadaten ein Lauf braucht.
- Probst, Wright, Boulesteix (2019): *Hyperparameters and Tuning Strategies for
  Random Forest*, WIREs Data Mining and Knowledge Discovery 9(3). Warum mehr
  Bäume selten schaden, aber Größe kosten.

### Tag 07 · Hyperparameter-Suche

- Bergstra, Bengio (2012): *Random Search for Hyper-Parameter Optimization*,
  JMLR 13.
- Cawley, Talbot (2010): *On Over-fitting in Model Selection and Subsequent
  Selection Bias in Performance Evaluation*, JMLR 11. Auswahl und Test.
- Akiba et al. (2019): *Optuna: A Next-generation Hyperparameter Optimization
  Framework*, KDD. Suche ohne festes Raster.

### Tag 08 · Model Registry und Freigabe

- Shankar et al. (2022): *Operationalizing Machine Learning: An Interview
  Study*, arXiv:2209.09125. Freigabe im Betrieb.

### Tag 09 · Data Versioning mit DVC I

- Polyzotis, Roy, Whang, Zinkevich (2018): *Data Lifecycle Challenges in
  Production Machine Learning: A Survey*, SIGMOD Record 47(2). Daten im Betrieb.
- Barrak, Eghan, Adams (2021): *On the Co-evolution of ML Pipelines and Source
  Code – Empirical Study of DVC Projects*, SANER. DVC in Projekten.

### Tag 10 · Data Versioning mit DVC II

- Schelter, Biessmann, Januschowski, Salinas, Seufert, Szarvas (2018): *On
  Challenges in Machine Learning Model Management*, IEEE Data Engineering
  Bulletin 41(4). Modellverwaltung.
- Gundersen, Kjensmo (2018): *State of the Art: Reproducibility in Artificial
  Intelligence*, AAAI-18.

### Tag 11 · Git, Branching und Pull Requests

- Bacchelli, Bird (2013): *Expectations, Outcomes, and Challenges of Modern Code
  Review*, ICSE 2013. Reviews finden weniger Fehler als erhofft, verbreiten aber
  Wissen.
- Sadowski, Söderberg, Church, Sipko, Bacchelli (2018): *Modern Code Review: A
  Case Study at Google*, ICSE-SEIP 2018. Kleine Änderungen, schnelle Reviews.
- Gousios, Pinzger, van Deursen (2014): *An Exploratory Study of the Pull-based
  Software Development Model*, ICSE 2014. Wovon abhängt, ob ein Pull Request
  angenommen wird.
- Potvin, Levenberg (2016): *Why Google Stores Billions of Lines of Code in a
  Single Repository*, Communications of the ACM 59(7). Zu ADR-0003.

### Tag 12 · Lockfile, Secrets und Infrastruktur als Code

- Meli, McNiece, Reaves (2019): *How Bad Can It Git? Characterizing Secret
  Leakage in Public GitHub Repositories*, NDSS 2019. Wie viele Schlüssel in
  öffentlichen Repositories stehen und wie lange.
- Rahman, Parnin, Williams (2019): *The Seven Sins: Security Smells in
  Infrastructure as Code Scripts*, ICSE 2019. Fehlermuster in IaC-Skripten,
  darunter hart codierte Geheimnisse.
- Rahman, Mahdavi-Hezaveh, Williams (2019): *A systematic mapping study of
  infrastructure as code research*, Information and Software Technology 108.
  Überblick über die Forschung zu IaC.
- Lamb, Zacchiroli (2022): *Reproducible Builds: Increasing the Integrity of
  Software Supply Chains*, IEEE Software 39(2). Warum feste Versionen und
  gleiche Builds zählen.

### Tag 13 · CI mit GitHub Actions

- Vasilescu, Yu, Wang, Devanbu, Filkov (2015): *Quality and Productivity
  Outcomes Relating to Continuous Integration in GitHub*, ESEC/FSE 2015. Mehr
  gemergte Pull Requests, ohne mehr Fehler, seit CI.
- Hilton, Tunnell, Huang, Marinov, Dig (2016): *Usage, Costs, and Benefits of
  Continuous Integration in Open-Source Projects*, ASE 2016. Wer CI nutzt,
  warum, und was es kostet.
- Beller, Gousios, Zaidman (2017): *Oops, My Tests Broke the Build: An
  Explorative Analysis of Travis CI with GitHub*, MSR 2017. Warum Builds rot
  werden, meist wegen Tests.
- Breck, Cai, Nielsen, Salib, Sculley (2017): *The ML Test Score: A Rubric for
  ML Production Readiness and Technical Debt Reduction*, IEEE BigData 2017.
  Welche Tests ein ML-System braucht, über den Code hinaus.

## Bücher (optional)

- Huyen (2022): *Designing Machine Learning Systems*, O'Reilly.
- Kleppmann (2017): *Designing Data-Intensive Applications*, O'Reilly.
- Humble, Farley (2010): *Continuous Delivery*, Addison-Wesley. Freigabe und
  Rollback (Tag 08), Deployment-Pipeline (Tag 13).
- Chacon, Straub (2014): *Pro Git*, 2. Auflage, Apress, frei auf
  git-scm.com/book (Tag 11).
- Morris (2020): *Infrastructure as Code*, 2. Auflage, O'Reilly (Tag 12).

## Online

- ml-ops.org (INNOQ): *MLOps Principles* (Versioning, Reproducibility)
- Google Cloud Architecture Center: *MLOps: Continuous delivery and automation
  pipelines in machine learning*
- Sato, Wider, Windheuser (2019): *Continuous Delivery for Machine Learning*,
  martinfowler.com
- scikit-learn User Guide: *Common pitfalls*, *Pipelines*, *Model persistence*
- Docker Docs: *Building best practices*, *Multi-stage builds*
- adr.github.io: Architecture Decision Records
- MLflow-Dokumentation (mlflow.org/docs/latest): *Tracking*, *Search Runs*
  (Filter wie `metrics.rmse_minuten < 5.1235`), *Automatic Logging*
  (`mlflow.sklearn.autolog`), *Model Registry* (Versionen, Aliase, Tags)
- DVC-Dokumentation (dvc.org/doc): *Get Started: Data Versioning*, *Data
  Pipelines*, *Remote Storage*
- pytest-Dokumentation: *Get Started*, *How to use fixtures*, *How to
  monkeypatch*
- GitHub Docs: *About pull request reviews*, *About rulesets* (Tag 11);
  pre-commit.com, ruff (docs.astral.sh/ruff)
- Driessen (2010): *A successful Git branching model*, nvie.com (Git Flow);
  trunkbaseddevelopment.com (Tag 11)

- Wiggins: *The Twelve-Factor App*, 12factor.net, Abschnitt *III. Config*
  (Tag 12); uv-Dokumentation (docs.astral.sh/uv): *Locking and syncing*,
  `uv pip compile`
- Terraform-Dokumentation (developer.hashicorp.com/terraform): *State*,
  *Dependency Lock File*; Provider aminueza/minio in der Terraform Registry;
  OpenTofu (opentofu.org) als freier Ableger (Tag 12)
- gitleaks (github.com/gitleaks/gitleaks), git filter-repo
  (github.com/newren/git-filter-repo); GitHub Docs: *Removing sensitive data
  from a repository*, *About secret scanning* (Tag 12)
- GitHub Docs (docs.github.com/actions): *Workflow syntax*, *Using jobs*
  (`needs`), *Caching dependencies*, *Adding a workflow status badge*; GitHub
  Docs: *Available rules for rulesets*, *Require status checks to pass* (Tag 13)
- setup-uv (github.com/astral-sh/setup-uv); Docker Docs: *Cache management
  with GitHub Actions* (docs.docker.com/build/ci/github-actions), Cache-Typ
  `gha`; Fowler: *Continuous Integration*, martinfowler.com (Tag 13)

## Tipps aus den Labs

- Prüfsumme einer Datei im Terminal: `sha256sum datei` (Linux),
  `shasum -a 256 datei` (macOS), `Get-FileHash datei` (PowerShell).
- Mehrere Varianten in einer Schleife: PowerShell
  `foreach ($b in 10,20,30) { docker run … --baeume $b }`, bash
  `for b in 10 20 30; do docker run … --baeume $b; done`.
- Läufe vergleichen: in MLflow Läufe anhaken, **Compare**, dann *Parallel
  Coordinates* oder *Scatter Plot* (`modell_mb` gegen `rmse_minuten`); bei
  einer Suche den Elternlauf aufklappen und die Kindläufe anhaken.
- Läufe mit Status *Failed* löschen: Haken davor, **Delete**.
- Freigabekriterien **vor** dem Ergebnis festlegen, sonst passt man die Grenze
  dem Ergebnis an.
- Den Alias in der Registry setzt eine zweite Person (Vier-Augen-Prinzip).
