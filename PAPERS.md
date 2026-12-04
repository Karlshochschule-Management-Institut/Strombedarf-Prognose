adr.github.io: Architecture Decision Records
Container | Boettiger (2015): *An Introduction to Docker for Reproducible Research*, ACM SIGOPS OSR 49(1) | 04 |
Data Leakage | Kaufman, Rosset, Perlich, Stitelman (2012): *Leakage in Data Mining: Formulation, Detection, and Avoidance*, ACM TKDD 6(4) | 02 |
Daten-Dokumentation | Gebru et al. (2021): *Datasheets for Datasets*, Communications of the ACM 64(12) | 05 |
Datensatz Predictive Maintenance | Saxena, Goebel, Simon, Eklund (2008): *Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation*, PHM08 | 04, 05 |
Deployment in der Praxis | Paleyes, Urma, Lawrence (2022): *Challenges in Deploying Machine Learning: A Survey of Case Studies*, ACM Computing Surveys 55(6) | 01 |
Docker Docs: *Building best practices*, *Multi-stage builds*
Experiment Tracking | Zaharia et al. (2018): *Accelerating the Machine Learning Lifecycle with MLflow*, IEEE Data Engineering Bulletin 41(4) | 06 |
Google Cloud Architecture Center: *MLOps: Continuous delivery and automation pipelines in machine learning*
Humble, Farley (2010): *Continuous Delivery*, Addison-Wesley (Tag 8:
Huyen (2022): *Designing Machine Learning Systems*, O'Reilly.
Kleppmann (2017): *Designing Data-Intensive Applications*, O'Reilly.
Leakage und Reproduzierbarkeit | Kapoor, Narayanan (2023): *Leakage and the Reproducibility Crisis in Machine-Learning-Based Science*, Patterns 4(9) | 02 |
Metadaten von Läufen | Schelter et al. (2017): *Automatically Tracking Metadata and Provenance of Machine Learning Experiments*, Workshop on ML Systems (NIPS) | 06 |
ml-ops.org (INNOQ): *MLOps Principles*
ML-Workflow | Amershi et al. (2019): *Software Engineering for Machine Learning: A Case Study*, ICSE-SEIP | 03 |
MLOps-Begriff, Rollen | Kreuzberger, Kühl, Hirschl (2023): *Machine Learning Operations (MLOps): Overview, Definition, and Architecture*, IEEE Access 11 | 01 |
Modell-Dokumentation | Mitchell et al. (2019): *Model Cards for Model Reporting*, FAT* | 05 |
Modellverwaltung | Vartak et al. (2016): *ModelDB: A System for Machine Learning Model Management*, HILDA-Workshop (SIGMOD) | 06 |
Produktionsreife | Breck et al. (2017): *The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction*, IEEE Big Data | 05 |
Random-Forest-Einstellungen | Probst, Wright, Boulesteix (2019): *Hyperparameters and Tuning Strategies for Random Forest*, WIREs Data Mining and Knowledge Discovery 9(3) | 06 |
Reproduzierbarkeit | Pineau et al. (2021): *Improving Reproducibility in Machine Learning Research*, JMLR 22 | 05 |
Sculley et al. (2015): *Hidden Technical Debt in Machine Learning Systems* (NeurIPS-Proceedings, frei verfügbar), Abschnitte 1–3 lesen. Die fünf wichtigsten Punkte notieren.
Technische Schulden in ML | Sculley et al. (2015): *Hidden Technical Debt in Machine Learning Systems*, NeurIPS 28 | 01 |
💡 Den Alias setzt eine zweite Person (Vier-Augen-Prinzip). Die Entscheidung
💡 Elternlauf aufklappen, die neun Kindläufe anhaken, **Compare**, dann
💡 Freigabekriterien **vor** dem Ergebnis festlegen. Wer die Grenze erst nach
💡 Läufe mit Status *Failed* löschen: Haken davor, **Delete**. Gelöschte
💡 Läufe vergleichen: in MLflow Läufe anhaken, **Compare**, dann *Parallel Coordinates* oder *Scatter Plot* (`modell_mb` gegen `rmse_minuten`).
💡 Mehrere Varianten in einer Schleife (PowerShell: `foreach ($b in 10,20,30) { docker run … --baeume $b }`, bash: `for b in 10 20 30; do docker run … --baeume $b; done`).
💡 Prüfsumme einer Datei im Terminal: `sha256sum datei` (Linux), `shasum -a 256 datei` (macOS), `Get-FileHash datei` (PowerShell).
📄 Akiba et al. (2019): *Optuna: A Next-generation Hyperparameter
📄 Bergstra, Bengio (2012): *Random Search for Hyper-Parameter Optimization*,
📄 Breck, Cai, Nielsen, Salib, Sculley (2017): *The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction*, IEEE Big Data – Checkliste im Stil von A4.
📄 Cawley, Talbot (2010): *On Over-fitting in Model Selection and Subsequent
📄 Gebru et al. (2021): *Datasheets for Datasets*, Communications of the ACM 64(12).
📄 Kreuzberger, Kühl, Hirschl (2023): *Machine Learning Operations (MLOps): Overview, Definition, and Architecture*, IEEE Access 11 – Rollen und Komponenten, passt zu A2.
📄 Mitchell et al. (2019): *Model Cards for Model Reporting*, FAT\* – was in
📄 Mitchell et al. (2019): *Model Cards for Model Reporting*, FAT\* – was in eine Modell-README gehört.
📄 Paleyes, Urma, Lawrence (2022): *Challenges in Deploying Machine Learning: A Survey of Case Studies*, ACM Computing Surveys 55(6).
📄 Pineau et al. (2021): *Improving Reproducibility in Machine Learning Research*, JMLR 22 – Reproduzierbarkeits-Checkliste.
📄 Probst, Wright, Boulesteix (2019): *Hyperparameters and Tuning Strategies for Random Forest*, WIREs Data Mining and Knowledge Discovery 9(3) – warum mehr Bäume selten schaden, aber Größe kosten.
📄 Schelter et al. (2017): *Automatically Tracking Metadata and Provenance of Machine Learning Experiments*, Workshop on ML Systems (NIPS) – welche Metadaten ein Lauf braucht.
📄 Sculley et al. (2015): *Hidden Technical Debt in Machine Learning Systems*, NeurIPS 28 – Pflichtlektüre A2.
📄 Shankar et al. (2022): *Operationalizing Machine Learning: An Interview
📄 Vartak et al. (2016): *ModelDB: A System for Machine Learning Model Management*, HILDA-Workshop (SIGMOD) – Experiment Tracking vor MLflow.
📄 Zaharia et al. (2018): *Accelerating the Machine Learning Lifecycle with MLflow*, IEEE Data Engineering Bulletin 41(4) – Ziele und Aufbau von MLflow.
📘 Humble, Farley (2010): *Continuous Delivery*, Addison-Wesley – Freigabe
📘 ml-ops.org: *MLOps Principles* (Versioning, Reproducibility) · scikit-learn: *Model persistence*.
📘 MLflow-Doku: *Automatic Logging* (`mlflow.sklearn.autolog`), *Search Runs*,
📘 MLflow-Doku: *Model Registry* (Versionen, Aliase, Tags,
📘 MLflow-Doku: *Tracking*, *Search Runs* (Filter wie `metrics.rmse_minuten < 5.1235`).
