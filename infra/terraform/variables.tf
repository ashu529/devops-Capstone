variable "app_name" {
  description = "Base name for CampusFlow Docker resources."
  type        = string
  default     = "campusflow"
}

variable "app_version" {
  description = "Tag/version applied to the CampusFlow image."
  type        = string
  default     = "1.0.0"
}

variable "host_port" {
  description = "Host port mapped to container port 5000."
  type        = number
  default     = 5000
}

variable "secret_key" {
  description = "Flask session signing key (pass via TF_VAR_secret_key; never hardcode in VCS)."
  type        = string
  sensitive   = true
  default     = ""
}
