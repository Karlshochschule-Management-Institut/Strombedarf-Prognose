FROM ghcr.io/astral-sh/uv:0.13.9-python3.14-trixie-slim
WORKDIR /work
COPY requirements.txt /tmp/requirements.txt
RUN uv pip install --system --no-cache -r /tmp/requirements.txt
ENV PYTHONWARNINGS=ignore
CMD ["bash"]