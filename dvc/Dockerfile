# AUFGABE Tag 9 A4.1: diese Datei nach team/ kopieren (alte ersetzen), dann im Wurzelordner: docker build -t team-dev:0.3 team
FROM python:3.14-slim
# Ab Tag 6: leise Git-Warnungen von MLflow, keine Nutzungsdaten an MLflow, Ausgaben sofort zeigen
# NEU an Tag 9: auch keine Nutzungsdaten an DVC
ENV GIT_PYTHON_REFRESH=quiet MLFLOW_DISABLE_TELEMETRY=true DVC_NO_ANALYTICS=1 PYTHONUNBUFFERED=1
# Ausgaben direkt ins Terminal, ohne Blättern
ENV DVC_PAGER=cat GIT_PAGER=cat

# NEU an Tag 9: Git für DVC, mit neutralem Namen für die Commits im Container
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN git config --system user.name "MLOps-Kurs" \
 && git config --system user.email "kurs@example.invalid" \
 && git config --system init.defaultBranch main \
 && git config --system --add safe.directory "*"

# Pakete installieren (als root)
# AUFGABE A4.1: in der Liste dvc==3.67.1 durch "dvc[s3]==3.67.1" ersetzen (S3-Zugang für MinIO),
# dann docker build -t team-dev:0.4 -f dvc/Dockerfile team
COPY <<"EOT" /tmp/requirements.txt
pandas==2.3.3
pyarrow==22.0.0
scikit-learn==1.7.2
matplotlib==3.10.7
requests==2.34.2
dvc[s3]==3.67.1
mlflow-skinny==3.18.0
EOT
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r /tmp/requirements.txt
# JupyterLab läuft als normaler Benutzer, nicht als root
RUN useradd --create-home kurs
USER kurs
WORKDIR /work

ENTRYPOINT /bin/bash
