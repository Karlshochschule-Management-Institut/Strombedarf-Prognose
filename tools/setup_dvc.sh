dvc remote modify minio endpointurl "${DVC_STORAGE_ENDPOINT_URL}"
dvc remote modify --local minio access_key_id "${DVC_STORAGE_USER}"
dvc remote modify --local minio secret_access_key "${DVC_STORAGE_PASSWORD}"
