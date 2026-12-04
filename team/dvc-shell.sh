podman run -e MLFLOW_TRACKING_URI=${MLFLOW_TRACKING_URI} -it -v ${WORKSPACE_ROOT}/:/work -w /work/team dvc-shell:${DVC_VERSION}
