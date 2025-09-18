# Azure Developer MCP - Quick Start Guide

Get your projects deployed to Azure in minutes with intelligent automation.

## 🚀 Installation

```bash
# Install the Azure MCP Server
pip install azure-developer-mcp

# Or install from source
git clone https://github.com/azure-mcp/azure-developer-mcp.git
cd azure-developer-mcp
pip install -e .
```

## ⚡ Setup (30 seconds)

### 1. Azure Authentication
```bash
# Login to Azure CLI (easiest method)
az login

# Verify your subscription
az account show
```

### 2. Configure Claude Desktop
Add to your Claude Desktop MCP configuration:

```json
{
  "mcpServers": {
    "azure": {
      "command": "python",
      "args": ["-m", "azure_mcp.server"]
    }
  }
}
```

## 📋 Usage Examples

### Deploy a Next.js App
```
Deploy my Next.js app to Azure dev environment with cost optimization

azure_deploy --project-path . --deployment-name myapp --environment dev
```

**What happens:**
- 🔍 Analyzes your Next.js project
- 🏗️ Provisions App Service, PostgreSQL (if detected), Storage
- 💰 Shows cost estimate with optimization suggestions
- 📝 Generates Bicep templates for Infrastructure as Code
- 🚀 Deploys to Azure

### Set Up CI/CD Pipeline
```
Create a CI/CD pipeline for GitHub with staging and production environments

azure_pipeline --action create --project-path . --pipeline-name deploy
```

**What happens:**
- 🔍 Detects GitHub repository
- 📝 Creates `.github/workflows/deploy.yml`
- 🛡️ Includes security scanning and tests
- 🌍 Sets up dev/staging/production environments
- 📋 Provides setup instructions for secrets

### Monitor Your Application
```
Show intelligent status and recommendations for my resources

azure_manage --action status --resource-group myapp-dev-rg
```

**What happens:**
- 📊 Shows resource health with status indicators
- 💡 Provides smart optimization recommendations
- 🎯 Environment-specific insights
- ⚡ Quick action commands

## 🎯 Core Features

### 1. `azure_deploy` - Smart Deployment
**Intelligent project analysis:**
- Detects React, Vue, Angular, Next.js, Node.js, Python, .NET
- Auto-provisions appropriate Azure services
- Optimizes costs based on environment (dev/staging/prod)
- Generates Infrastructure as Code (Bicep templates)

**Example cost optimization:**
```
Base Cost: $73/month → Optimized: $18/month (75% savings)
- Use F1 (Free) tier for dev instead of S1
- Auto-shutdown during off-hours
- Downgrade database to Basic tier
```

### 2. `azure_pipeline` - Zero-Config CI/CD
**Automatic workflow generation:**
- GitHub Actions or Azure DevOps detection
- Environment-specific deployments
- Built-in security scanning
- Automated testing integration

**Features included:**
- ✅ Build automation
- ✅ Automated testing
- ✅ Security scanning
- ✅ Multi-environment deployment
- ✅ Approval gates for production

### 3. `azure_manage` - Intelligent Operations
**Smart monitoring:**
- Resource health analysis
- Environment-specific recommendations
- Cost optimization suggestions
- Performance insights

## 🌟 Real-World Scenarios

### Scenario 1: Startup MVP
```bash
# Deploy React app for free
azure_deploy --project-path . --deployment-name startup-mvp --environment dev

# Result: $0/month with Static Web App Free tier
```

### Scenario 2: Growing SaaS
```bash
# Production deployment with monitoring
azure_deploy --project-path . --deployment-name saas-app --environment production

# Set up CI/CD
azure_pipeline --action create --environments dev,staging,production

# Monitor and optimize
azure_manage --action status --resource-group saas-app-prod-rg
```

### Scenario 3: Enterprise Application
```bash
# Cost estimation first
azure_deploy --project-path . --deployment-name enterprise-app --environment production --config '{"estimate_only": true}'

# Deploy with optimizations
azure_deploy --project-path . --deployment-name enterprise-app --environment production

# Set up comprehensive monitoring
azure_manage --action monitor --resource-group enterprise-app-prod-rg
```

## 🔧 Advanced Configuration

### Custom Environment Settings
Create `azure-mcp.toml` in your project:

```toml
[project]
name = "my-awesome-app"
database = "postgresql"
storage = true

[environments.dev]
sku = "F1"
database_tier = "Basic"
auto_shutdown = true

[environments.production]
sku = "P1"
database_tier = "Standard"
instances = 3
enable_cdn = true
enable_monitoring = true
```

### Cost Control
```bash
# Set budget limits
azure_deploy --config '{"cost_limit": 100}'  # $100/month max

# Get cost comparison across environments
azure_manage --action costs --resource-group all
```

## 🆘 Troubleshooting

### Authentication Issues
```bash
# Verify Azure login
az account show

# Re-login if needed
az login

# Check subscription permissions
az role assignment list --assignee $(az account show --query user.name -o tsv)
```

### Common Issues

**Issue**: "No Azure subscription ID found"
**Solution**:
```bash
az login
# or set explicitly:
export AZURE_SUBSCRIPTION_ID="your-subscription-id"
```

**Issue**: "Permission denied" errors
**Solution**: Ensure your account has **Contributor** role on the subscription

**Issue**: "Resource name already exists"
**Solution**: Use a unique deployment name or check existing resources

## 📚 Next Steps

1. **Deploy your first app**: Start with `azure_deploy`
2. **Set up automation**: Add CI/CD with `azure_pipeline`
3. **Monitor and optimize**: Use `azure_manage` for ongoing operations
4. **Scale up**: Upgrade SKUs and add environments as you grow

## 🤝 Getting Help

- **Documentation**: Full docs in `/docs` directory
- **Issues**: Report bugs at GitHub issues
- **Examples**: Check `/examples` for project templates

---

**Ready to deploy?** Start with: `azure_deploy --project-path . --deployment-name my-app --environment dev`