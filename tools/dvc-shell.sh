podman run -e MLFLOW_TRACKING_URI=${MLFLOW_TRACKING_URI} \
           -e DVC_STORAGE_ENDPOINT_URL=${DVC_STORAGE_ENDPOINT_URL} \
           -it \
           -v ${WORKSPACE_ROOT}/:/work \
           -w "/work/${PWD##*/}" \
           dvc-shell:${DVC_VERSION}
