#!/bin/bash

# Azure MCP Server - Container Instance Deployment Script
# This script deploys the Azure MCP server using Azure Container Instances
# which works better with new Azure subscriptions that don't have App Service quotas

set -e

# Configuration
RESOURCE_GROUP="azuremcpserver-dev"
CONTAINER_NAME="azure-mcp-server"
IMAGE_NAME="azure-mcp:latest"
LOCATION="eastus"
CPU=1
MEMORY=2
PORT=8080

echo "🚀 Deploying Azure MCP Server using Container Instances..."

# Step 1: Build Docker image locally
echo "📦 Building Docker image..."
docker build -t $IMAGE_NAME .

# Step 2: Create Azure Container Registry (ACR)
ACR_NAME="azuremcpregistry"
echo "🏭 Creating Azure Container Registry..."
az acr create \
  --resource-group $RESOURCE_GROUP \
  --name $ACR_NAME \
  --sku Basic \
  --admin-enabled true \
  --location $LOCATION

# Step 3: Login to ACR and push image
echo "📤 Pushing image to Azure Container Registry..."
az acr login --name $ACR_NAME
docker tag $IMAGE_NAME $ACR_NAME.azurecr.io/$IMAGE_NAME
docker push $ACR_NAME.azurecr.io/$IMAGE_NAME

# Step 4: Get ACR credentials
ACR_SERVER=$(az acr show --name $ACR_NAME --query loginServer --output tsv)
ACR_USERNAME=$(az acr credential show --name $ACR_NAME --query username --output tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR_NAME --query passwords[0].value --output tsv)

# Step 5: Deploy to Container Instance
echo "🌟 Deploying to Azure Container Instances..."
az container create \
  --resource-group $RESOURCE_GROUP \
  --name $CONTAINER_NAME \
  --image $ACR_SERVER/$IMAGE_NAME \
  --registry-login-server $ACR_SERVER \
  --registry-username $ACR_USERNAME \
  --registry-password $ACR_PASSWORD \
  --dns-name-label azure-mcp-server-$(date +%s) \
  --ports $PORT \
  --cpu $CPU \
  --memory $MEMORY \
  --os-type Linux \
  --location $LOCATION \
  --environment-variables \
    PORT=$PORT \
    AZURE_SUBSCRIPTION_ID=$(az account show --query id --output tsv)

# Step 6: Get the public URL
FQDN=$(az container show \
  --resource-group $RESOURCE_GROUP \
  --name $CONTAINER_NAME \
  --query ipAddress.fqdn \
  --output tsv)

echo ""
echo "✅ Deployment completed successfully!"
echo "🌐 Azure MCP Server URL: http://$FQDN:$PORT"
echo "📋 Container Status:"
az container show \
  --resource-group $RESOURCE_GROUP \
  --name $CONTAINER_NAME \
  --query "{State:instanceView.state,FQDN:ipAddress.fqdn}" \
  --output table

echo ""
echo "🔧 To view logs:"
echo "az container logs --resource-group $RESOURCE_GROUP --name $CONTAINER_NAME"
echo ""
echo "🗑️ To delete the deployment:"
echo "az container delete --resource-group $RESOURCE_GROUP --name $CONTAINER_NAME --yes"