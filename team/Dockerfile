FROM python:3.14-slim
# AUFGABE Tag 12 A4.5: nach dem Merge von A4.1 im Wurzelordner bauen: docker build -t team-dev:0.5 team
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
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# JupyterLab läuft als normaler Benutzer, nicht als root
RUN useradd --create-home kurs
USER kurs
WORKDIR /work

EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser"]
