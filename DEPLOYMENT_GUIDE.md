# Azure Developer MCP Server - Deployment Guide

This guide walks you through deploying the Azure Developer MCP Server and using it to deploy your applications to Azure.

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the Azure MCP Server
cd azure.server

# Run the installation script
./scripts/install.sh

# Verify installation
./scripts/verify.py
```

### 2. First Deployment

```bash
# Navigate to your project
cd my-web-app

# Deploy with Azure MCP
azure-mcp deploy --name my-app --environment dev
```

## 📋 Prerequisites

### Required Software

- **Python 3.9+**: The MCP server is built in Python
- **Azure CLI**: For authentication and Azure operations
- **Git**: For source code management (recommended)

### Azure Requirements

- **Active Azure Subscription**: You need a valid Azure subscription
- **Appropriate Permissions**: Contributor or Owner role on the subscription
- **Resource Quotas**: Ensure you have sufficient quotas for the resources you plan to create

### Authentication Setup

1. **Install Azure CLI**:
   ```bash
   # Linux/WSL
   curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

   # macOS
   brew install azure-cli

   # Windows
   # Download from https://aka.ms/installazurecliwindows
   ```

2. **Login to Azure**:
   ```bash
   az login
   ```

3. **Set Default Subscription** (if you have multiple):
   ```bash
   az account set --subscription "Your Subscription Name"
   ```

## 🏗️ Installation Methods

### Method 1: Automated Installation (Recommended)

```bash
cd azure.server
./scripts/install.sh
```

This script will:
- ✅ Check Python version compatibility
- ✅ Install Azure CLI if needed
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Verify Azure authentication
- ✅ Run installation tests

### Method 2: Manual Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install package
pip install -e .

# Verify installation
azure-mcp --version
```

### Method 3: Development Installation

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest
```

## 🔧 Configuration

### Global Configuration

Set default preferences for all projects:

```bash
# Set default subscription
azure-mcp config set subscription "your-subscription-id"

# Set default region
azure-mcp config set region "eastus"

# Set cost optimization level
azure-mcp config set cost-optimization "standard"
```

### Project-Specific Configuration

Create `azure-mcp.toml` in your project root:

```toml
[project]
name = "my-application"
type = "auto"  # or specific: "react", "nodejs", "python", etc.

[environments.dev]
region = "eastus"
sku = "Free"

[environments.production]
region = "eastus"
sku = "Standard"
instances = 2
database = "postgresql"
enable_monitoring = true
```

## 📦 Deployment Workflows

### Workflow 1: Simple Static Site

**Project**: React/Vue/Angular application

```bash
# 1. Analyze project
azure-mcp validate-project .

# 2. Deploy to development
azure-mcp deploy --name portfolio --environment dev

# 3. Deploy to production with CDN
azure-mcp deploy --name portfolio --environment production \
  --enable-cdn --custom-domain portfolio.example.com
```

**Result**: Static Web App with global CDN, SSL certificate, and custom domain.

### Workflow 2: Full-Stack Application

**Project**: Node.js API with database

```bash
# 1. Deploy backend API
azure-mcp deploy --name api --environment production \
  --database postgresql --enable-redis --enable-monitoring

# 2. Create CI/CD pipeline
azure-mcp pipeline create --name api-cicd \
  --triggers main --environments staging,production \
  --tests --security-scan

# 3. Monitor and scale
azure-mcp manage --action monitor --resource-group api-production
azure-mcp manage --action scale --instances 3
```

**Result**: Scalable App Service with PostgreSQL, Redis, CI/CD pipeline, and monitoring.

### Workflow 3: Enterprise Application

**Project**: Multi-service application with infrastructure as code

```bash
# 1. Generate cost estimate
azure-mcp deploy --name enterprise-app --environment production \
  --estimate-only

# 2. Deploy with full infrastructure
azure-mcp deploy --name enterprise-app --environment production \
  --database postgresql --enable-redis --enable-monitoring \
  --enable-keyvault --scaling auto

# 3. Set up comprehensive pipeline
azure-mcp pipeline create --name enterprise-cicd \
  --environments staging,production \
  --tests --security-scan --code-quality --approval-required

# 4. Monitor costs and performance
azure-mcp manage --action costs --budget 500 --alerts
azure-mcp manage --action monitor --metrics performance,errors,costs
```

**Result**: Enterprise-grade deployment with auto-scaling, security, compliance, and cost management.

## 🔄 CI/CD Integration

### Azure DevOps Integration

The Azure MCP server generates complete Azure DevOps pipeline configurations:

```yaml
# Generated pipeline includes:
- Build automation (npm, pip, dotnet)
- Automated testing with coverage
- Security vulnerability scanning
- Multi-environment deployment
- Approval gates for production
- Infrastructure as Code (Bicep)
```

### GitHub Actions Integration

For GitHub users, the server can generate GitHub Actions workflows:

```bash
azure-mcp pipeline create --provider github \
  --name github-cicd --environments staging,production
```

## 💰 Cost Management

### Cost Estimation

Get cost estimates before deployment:

```bash
azure-mcp deploy --name my-app --environment production --estimate-only
```

**Sample Output**:
```
💰 Monthly Cost Estimate (Production):
├── App Service (Standard S1): $73/month
├── PostgreSQL (Basic): $25/month
├── Redis Cache (Basic): $16/month
├── Application Insights: $5/month
└── Total: ~$119/month
```

### Cost Optimization Strategies

1. **Environment-Specific Sizing**:
   - Dev: Free tiers and minimal resources
   - Staging: Shared resources
   - Production: Right-sized with monitoring

2. **Auto-Scaling Configuration**:
   ```toml
   [environments.production]
   scaling = "auto"
   min_instances = 1
   max_instances = 5
   cpu_threshold = 70
   ```

3. **Cost Alerts**:
   ```bash
   azure-mcp manage --action cost-alert --budget 100 --threshold 80
   ```

## 🛡️ Security Best Practices

### Authentication & Authorization

- **Managed Identity**: Automatic identity management for Azure services
- **Key Vault Integration**: Secure storage for secrets and certificates
- **RBAC**: Role-based access control for team management

### Security Features

1. **Automatic SSL/TLS**: All deployments get HTTPS by default
2. **Network Security**: Security groups with minimal required access
3. **Secret Management**: Integration with Azure Key Vault
4. **Vulnerability Scanning**: Automated security scans in CI/CD

### Configuration Example

```toml
[security]
enable_https_only = true
enable_managed_identity = true
key_vault_integration = true
```

## 📊 Monitoring & Management

### Application Monitoring

```bash
# Get application metrics
azure-mcp manage --action monitor --resource-group my-app-prod \
  --metrics performance,errors,availability

# View application logs
azure-mcp manage --action logs --resource-group my-app-prod \
  --lines 100 --follow
```

### Resource Management

```bash
# Scale application
azure-mcp manage --action scale --instances 3

# Restart application
azure-mcp manage --action restart

# Get cost analysis
azure-mcp manage --action costs --period 30days
```

### Health Checks

```bash
# Check deployment status
azure-mcp manage --action status --resource-group my-app-prod

# Monitor application health
azure-mcp manage --action monitor --metrics health,performance
```

## 🚨 Troubleshooting

### Common Issues

#### Authentication Problems

**Issue**: `Azure CLI not authenticated`
```bash
# Solution
az login
az account set --subscription "your-subscription-id"
azure-mcp test-auth
```

#### Deployment Failures

**Issue**: `Resource group already exists`
```bash
# Check existing resources
azure-mcp manage --action status --resource-group existing-rg

# Use different name or region
azure-mcp deploy --name my-app-v2 --environment dev
```

#### Permission Issues

**Issue**: `Insufficient permissions to create resources`
- Ensure you have Contributor role on the subscription
- Check resource provider registrations
- Verify subscription quotas

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
# Enable debug logging
export AZURE_MCP_LOG_LEVEL=DEBUG

# Run with verbose output
azure-mcp deploy --name my-app --environment dev --verbose
```

### Log Files

Check log files for detailed error information:
- **Application logs**: `~/.azure-mcp/logs/`
- **Azure CLI logs**: `~/.azure/logs/`
- **Deployment logs**: Available via Azure portal

## 📚 Advanced Usage

### Custom Bicep Templates

The server generates Infrastructure as Code templates:

```bash
# Generated files:
deployments/
├── main.bicep              # Main infrastructure
├── parameters.dev.json     # Dev environment
├── parameters.prod.json    # Production environment
└── modules/               # Reusable modules
```

### Environment Variables

Configure deployment through environment variables:

```bash
export AZURE_SUBSCRIPTION_ID="your-subscription-id"
export AZURE_RESOURCE_GROUP_PREFIX="mycompany"
export AZURE_DEFAULT_REGION="eastus"
```

### Batch Operations

Deploy multiple applications:

```bash
# Deploy multiple environments
for env in dev staging production; do
  azure-mcp deploy --name my-app --environment $env
done
```

## 🤝 Support & Community

### Getting Help

1. **Documentation**: Check README.md and examples/
2. **GitHub Issues**: Report bugs and request features
3. **Discussions**: Ask questions and share experiences

### Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

### Updates

Keep Azure MCP Server updated:

```bash
# Update to latest version
pip install --upgrade azure-developer-mcp

# Verify update
azure-mcp --version
```

---

**Ready to deploy?** Start with `azure-mcp validate-project .` to analyze your project! 🚀