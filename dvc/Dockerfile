# Das eine Werkzeug-Image für DVC und das Arbeiten an taxi/ und team/: Python, Git, uv, DVC mit S3-Zugang (MinIO),
# JupyterLab und alle Pakete aus uv.lock. Der Code kommt über den Mount nach /work.
# Bauen, im Wurzelordner:  docker build -f dvc/Dockerfile -t shango-dvc:1 .   (oder: just dvc-build)
FROM python:3.14-slim

# uv in der Kursversion. Pakete kommen nur aus uv.lock (--frozen): jedes Image hat dieselben Versionen.
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv

# Git für DVC. Cache-Volumes (--mount=type=cache) halten die heruntergeladenen Pakete zwischen den Builds, sie landen
# nicht im Image. Das Debian-Image löscht den apt-Cache nach jedem Aufruf, das schalten wir dafür ab.
RUN rm -f /etc/apt/apt.conf.d/docker-clean \
 && echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/keep-cache
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt-get update && apt-get install -y --no-install-recommends git
# Mit neutralem Namen für die Commits im Container, der Ordner aus dem Mount gilt als sicher
RUN git config --system user.name "MLOps-Kurs" \
 && git config --system user.email "kurs@example.invalid" \
 && git config --system init.defaultBranch main \
 && git config --system --add safe.directory "*"

# uv arbeitet mit dem Python des Images (nicht mit einem heruntergeladenen) und legt die Umgebung nach /opt/venv.
# Leise Git-Warnungen von MLflow, keine Nutzungsdaten an MLflow und DVC, Ausgaben sofort und ohne Blättern.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv UV_PYTHON_PREFERENCE=only-system UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 \
    PATH=/opt/venv/bin:$PATH \
    GIT_PYTHON_REFRESH=quiet MLFLOW_DISABLE_TELEMETRY=true DVC_NO_ANALYTICS=1 PYTHONUNBUFFERED=1 \
    DVC_PAGER=cat GIT_PAGER=cat

# Nur pyproject.toml und uv.lock in den Build kopieren (siehe .dockerignore): ändert sich Code, bleibt diese Schicht im Cache.
# --no-default-groups: ohne dev (jupytext) und test (pytest), die brauchen wir im Image nicht.
COPY pyproject.toml uv.lock /tmp/shango/
# Cache-Volume für uv: bei neuer uv.lock werden nur geänderte Pakete neu geladen (UV_LINK_MODE=copy, siehe oben).
RUN --mount=type=cache,target=/root/.cache/uv \
    cd /tmp/shango && uv sync --frozen --no-default-groups --no-install-project

# Als normaler Benutzer arbeiten, nicht als root
RUN useradd --create-home kurs
USER kurs
WORKDIR /work

# JupyterLab (Team, Tag 4): docker run -p 8888:8888 … shango-dvc:1 jupyter lab --ip=0.0.0.0 --no-browser
EXPOSE 8888
CMD ["bash"]
