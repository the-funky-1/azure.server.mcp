# GitHub Secrets Setup Instructions

## Required Secrets

Add the following secrets to your GitHub repository:

### Azure Service Principal Secrets
1. Go to your GitHub repository
2. Navigate to Settings > Secrets and variables > Actions
3. Click "New repository secret" and add:

```
AZURE_CLIENT_ID=your-service-principal-client-id
AZURE_TENANT_ID=your-azure-tenant-id
AZURE_SUBSCRIPTION_ID=your-azure-subscription-id
```

### Service Principal Setup (Azure CLI)
```bash
# Create service principal
az ad sp create-for-rbac --name "github-actions-sp" --role contributor \
  --scopes /subscriptions/your-subscription-id \
  --sdk-auth

# Copy the output JSON and use the values:
# clientId -> AZURE_CLIENT_ID
# clientSecret -> AZURE_CLIENT_SECRET (if using secrets)
# tenantId -> AZURE_TENANT_ID
# subscriptionId -> AZURE_SUBSCRIPTION_ID
```

### For Static Web Apps (additional)
```
AZURE_STATIC_WEB_APPS_API_TOKEN=your-static-web-app-deployment-token
```

## Environment Protection Rules

1. Go to Settings > Environments
2. Create environments: dev, staging, production
3. For production:
   - Add required reviewers
   - Add deployment branches rule (main only)
   - Add environment secrets if needed

## Branch Protection Rules

1. Go to Settings > Branches
2. Add rule for main branch:
   - Require status checks to pass
   - Require branches to be up to date
   - Include administrators
