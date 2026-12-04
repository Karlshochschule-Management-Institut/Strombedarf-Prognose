dvc remote modify minio endpointurl "${DVC_STORAGE_ENDPOINT_URL}"
dvc remote modify --local minio access_key_id kurs
dvc remote modify --local minio secret_access_key kurs-minio-2026
