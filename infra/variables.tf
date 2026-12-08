variable "dvc_storage_endpoint_host" {}
variable "dvc_storage_endpoint_port" {}
locals {
  dvc_storage_endpoint_endpoint = "${var.dvc_storage_endpoint_host}:${var.dvc_storage_endpoint_port}"
}
