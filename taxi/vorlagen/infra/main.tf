# Der Bucket für die Daten des Taxi-Projekts, angelegt mit Terraform statt von Hand.
# Die Zugangsdaten stehen nicht hier, Terraform liest sie aus MINIO_USER und MINIO_PASSWORD (.env).
terraform {
  required_providers {
    minio = {
      source  = "aminueza/minio"
      version = "3.46.4"
    }
  }
}

provider "minio" {
  minio_server = "host.docker.internal:9000"
}

resource "minio_s3_bucket" "taxi" {
  bucket = "taxi-daten"
}
