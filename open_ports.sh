#!/usr/bin/env bash
set -euo pipefail

kubectl wait --for=condition=available deployment --all -n kubeflow --timeout=900s
kubectl port-forward -n kubeflow svc/ml-pipeline-ui 8080:80