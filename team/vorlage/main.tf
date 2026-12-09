# Der Bucket für die Daten des Team-Projekts, angelegt mit Terraform.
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

# AUFGABE Tag 12 A4.3: team-PROJEKT durch team-strombedarf ersetzen, dann nach team/infra/main.tf kopieren
resource "minio_s3_bucket" "daten" {
  # statt PROJEKT den Namen Ihres Projekts: predictive-maintenance, strombedarf oder github-triage
  bucket = "team-PROJEKT"
}
