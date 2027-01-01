output "acr_login_server" {
  description = "Address of the container registry"
  value       = azurerm_container_registry.main.login_server
}


output "aks_name" {
  description = "Name of the AKS cluster"
  value       = azurerm_kubernetes_cluster.main.name
}


output "github_client_id" {
  description = "Client ID used by GitHub Actions to sign in"
  value       = azurerm_user_assigned_identity.github.client_id
}