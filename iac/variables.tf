variable "name" {
  description = "Name of the Azure Function App"
  type        = string
}

variable "resource_group_name" {
  description = "Resource Group name"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
}

variable "storage_account_suffix" {
  description = "Suffix for storage account name"
  type        = string
  default     = "sa"
}

variable "storage_account_tier" {
  description = "Storage account tier"
  type        = string
  default     = "Standard"
}

variable "storage_account_replication_type" {
  description = "Storage replication type"
  type        = string
  default     = "LRS"
}

variable "os_type" {
  description = "OS type for App Service Plan"
  type        = string
  default     = "Linux"
}

variable "service_plan_sku" {
  description = "App Service Plan SKU"
  type        = string
  default     = "Y1"
}

variable "python_version" {
  description = "Python runtime version"
  type        = string
  default     = "3.10"
}
