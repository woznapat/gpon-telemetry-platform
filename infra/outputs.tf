output "acr_login_server" {
  description = "Address of the container registry"
  value       = azurerm_container_registry.main.login_server
}