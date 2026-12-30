variable "umgebung" {
  type    = string
  default = "prod"
}

variable "subnetze" {
  type    = list(string)
  default = ["web", "app", "db"]
}

resource "terraform_data" "netz" {
  input            = "vnet-${var.umgebung}"
  triggers_replace = [var.umgebung]
}

resource "terraform_data" "subnetz" {
  count            = length(var.subnetze)
  input            = var.subnetze[count.index]
  triggers_replace = [var.subnetze[count.index]]
}
