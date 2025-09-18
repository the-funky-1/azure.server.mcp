# Azure MCP Tools Reference

Complete reference for all Azure MCP tools with parameters, examples, and use cases.

## 🛠️ Tool Overview

| Tool | Purpose | Key Features |
|------|---------|--------------|
| `azure_deploy` | Smart deployment | Project analysis, cost optimization, IaC generation |
| `azure_pipeline` | CI/CD automation | GitHub Actions/Azure DevOps, multi-environment |
| `azure_manage` | Operations & monitoring | Health analysis, cost insights, recommendations |

---

## 🚀 azure_deploy

**Purpose**: Deploy applications to Azure with intelligent project analysis and service provisioning.

### Parameters

```typescript
{
  project_path: string,           // Path to project directory
  deployment_name: string,        // Name for deployment (resource naming)
  environment: "dev" | "staging" | "production",
  config?: {
    region?: string,              // Azure region (default: eastus)
    resource_group?: string,      // Custom RG name
    project_type?: string,        // Override detected type
    database?: string,            // Database type
    enable_redis?: boolean,       // Redis cache
    enable_cdn?: boolean,         // CDN for static assets
    custom_domain?: string,       // Custom domain
    scaling?: string,             // Scaling configuration
    estimate_only?: boolean       // Cost estimate only
  }
}
```

### Examples

#### Basic Deployment
```json
{
  "project_path": ".",
  "deployment_name": "my-app",
  "environment": "dev"
}
```

#### Production with Custom Configuration
```json
{
  "project_path": "./my-nextjs-app",
  "deployment_name": "saas-platform",
  "environment": "production",
  "config": {
    "region": "westus2",
    "enable_cdn": true,
    "custom_domain": "app.example.com",
    "scaling": "auto"
  }
}
```

#### Cost Estimation Only
```json
{
  "project_path": ".",
  "deployment_name": "cost-analysis",
  "environment": "production",
  "config": {
    "estimate_only": true
  }
}
```

### Project Type Detection

**Automatic detection based on:**

| Files Found | Detected Type | Azure Service | Runtime |
|-------------|---------------|---------------|---------|
| `package.json` + React | react | Static Web App | NODE\|18-lts |
| `package.json` + Vue | vue | Static Web App | NODE\|18-lts |
| `package.json` + Angular | angular | Static Web App | NODE\|18-lts |
| `next.config.js` | nextjs | App Service | NODE\|18-lts |
| `manage.py` | python_django | App Service | PYTHON\|3.11 |
| `requirements.txt` + Flask | python_flask | App Service | PYTHON\|3.11 |
| `requirements.txt` + FastAPI | python_fastapi | App Service | PYTHON\|3.11 |
| `*.csproj` | dotnet | App Service | DOTNETCORE\|7.0 |
| `Dockerfile` | docker | Container Instances | docker |

### Cost Optimization Features

**Environment-based defaults:**

```yaml
dev:
  sku: "F1"              # Free tier
  database_tier: "Basic"
  auto_shutdown: true    # Saves 60% on compute

staging:
  sku: "B1"              # Basic tier
  database_tier: "Standard"
  instances: 1

production:
  sku: "S1"              # Standard tier
  database_tier: "Standard"
  instances: 2
  enable_cdn: true
  enable_monitoring: true
```

**Smart recommendations:**
- Free tiers for development
- Auto-shutdown schedules
- Reserved instances for production
- Storage tier optimization
- Database right-sizing

### Output Files Generated

```
📁 Project Directory
├── deployments/
│   ├── main.bicep              # Infrastructure template
│   ├── parameters.dev.json     # Environment parameters
│   └── parameters.prod.json
└── .azure/
    └── deployment-history.json # Rollback capability
```

---

## ⚙️ azure_pipeline

**Purpose**: Create and manage Azure DevOps CI/CD pipelines or GitHub Actions workflows.

### Parameters

```typescript
{
  action: "create" | "update" | "status" | "trigger" | "delete",
  project_path?: string,        // Project directory
  pipeline_name?: string,       // Pipeline name
  config?: {
    triggers?: string[],        // Git branches (default: ["main"])
    environments?: string[],    // Target environments
    tests?: boolean,           // Enable testing (default: true)
    security_scan?: boolean,   // Security scanning (default: true)
    code_quality?: boolean,    // Code quality analysis
    approval_required?: boolean // Approval gates
  }
}
```

### Examples

#### Create GitHub Actions Workflow
```json
{
  "action": "create",
  "project_path": ".",
  "pipeline_name": "deploy-to-azure",
  "config": {
    "triggers": ["main", "develop"],
    "environments": ["dev", "staging", "production"],
    "tests": true,
    "security_scan": true,
    "approval_required": true
  }
}
```

#### Create Azure DevOps Pipeline
```json
{
  "action": "create",
  "project_path": "./backend-api",
  "pipeline_name": "api-ci-cd",
  "config": {
    "environments": ["staging", "production"],
    "code_quality": true,
    "approval_required": true
  }
}
```

#### Check Pipeline Status
```json
{
  "action": "status",
  "pipeline_name": "deploy-to-azure"
}
```

### Platform Detection

**GitHub Actions** created when:
- `.github` directory exists
- Git remote contains `github.com`

**Azure DevOps** created when:
- Not a GitHub repository
- Default choice for Azure-hosted projects

### Generated Workflows

#### GitHub Actions Features
- **Multi-environment deployment**: Dev → Staging → Production
- **Security scanning**: CodeQL, dependency audit
- **Test automation**: Framework-specific test commands
- **Artifact management**: Build outputs, test results
- **Environment protection**: Approval gates, branch restrictions

#### Azure DevOps Features
- **Multi-stage pipelines**: Build → Test → Deploy
- **Variable groups**: Environment-specific configuration
- **Approval gates**: Manual approval for production
- **Agent pools**: Appropriate runners for project type

### Files Created

**GitHub Actions:**
```
📁 .github/workflows/
├── deploy-to-azure.yml      # Main workflow
└── docs/
    └── github-secrets-setup.md
```

**Azure DevOps:**
```
📁 .azure-pipelines/
├── deploy-pipeline.yml      # Main pipeline
├── scripts/
│   └── deploy.sh           # Deployment script
├── environment.staging.json
└── environment.production.json
```

---

## 📊 azure_manage

**Purpose**: Manage Azure resources, monitor applications, and analyze costs with intelligent insights.

### Parameters

```typescript
{
  action: "status" | "monitor" | "scale" | "costs" | "logs" | "restart" | "stop" | "start",
  resource_group?: string,      // Target resource group
  resource_name?: string,       // Specific resource
  config?: {
    metrics?: string[],         // Metrics to retrieve
    time_range?: string,        // Time period (1h, 24h, 7d)
    scale_instances?: number,   // Instance count for scaling
    cost_period?: string,       // Cost analysis period
    log_lines?: number         // Number of log lines
  }
}
```

### Examples

#### Intelligent Resource Status
```json
{
  "action": "status",
  "resource_group": "myapp-prod-rg"
}
```

**Output includes:**
- 🟢🟡🔴 Health indicators for each resource
- 💡 Smart optimization recommendations
- 🎯 Environment-specific insights
- ⚡ Quick action commands

#### Performance Monitoring
```json
{
  "action": "monitor",
  "resource_group": "myapp-prod-rg",
  "resource_name": "myapp-prod-app",
  "config": {
    "metrics": ["performance", "errors", "costs"],
    "time_range": "24h"
  }
}
```

#### Cost Analysis with Optimization
```json
{
  "action": "costs",
  "resource_group": "myapp-prod-rg",
  "config": {
    "cost_period": "30d"
  }
}
```

#### Scale Application
```json
{
  "action": "scale",
  "resource_group": "myapp-prod-rg",
  "resource_name": "myapp-prod-app",
  "config": {
    "scale_instances": 3
  }
}
```

#### Stream Application Logs
```json
{
  "action": "logs",
  "resource_group": "myapp-prod-rg",
  "config": {
    "log_lines": 100
  }
}
```

### Intelligence Features

#### Smart Status Analysis
- **Health detection**: Automatic health scoring based on metrics
- **Performance insights**: CPU, memory, response time analysis
- **Cost optimization**: Environment-specific recommendations
- **Security recommendations**: Best practice validation

#### Environment-Aware Recommendations

**Development environment:**
- 💰 Auto-shutdown schedules
- 📉 Lower-tier resource suggestions
- 🔄 Simplified monitoring setup

**Staging environment:**
- 🔄 Production configuration mirroring
- 🧪 Testing automation setup
- 📊 Performance baseline establishment

**Production environment:**
- 🛡️ Backup and disaster recovery
- 📊 Comprehensive monitoring alerts
- 💰 Reserved instance optimization

#### Cost Intelligence
- **Usage pattern analysis**: Identify underutilized resources
- **Right-sizing recommendations**: Optimal SKU suggestions
- **Reserved instance opportunities**: Long-term savings identification
- **Auto-shutdown scheduling**: Development environment optimization

### Monitoring Metrics

| Metric Category | Metrics Included |
|----------------|------------------|
| **Performance** | Requests/hour, Response time, CPU usage, Memory usage |
| **Errors** | HTTP 4xx/5xx, Application exceptions, Failed requests |
| **Costs** | Daily spend, Month-to-date, Projected monthly |
| **Security** | Failed authentication, Unusual traffic patterns |

---

## 🌟 Advanced Usage Patterns

### Multi-Environment Workflow
```bash
# 1. Deploy to dev with cost estimation
azure_deploy --project-path . --deployment-name myapp --environment dev --config '{"estimate_only": true}'

# 2. Deploy to dev
azure_deploy --project-path . --deployment-name myapp --environment dev

# 3. Set up CI/CD pipeline
azure_pipeline --action create --environments dev,staging,production

# 4. Monitor development environment
azure_manage --action status --resource-group myapp-dev-rg

# 5. Deploy to staging via pipeline trigger
azure_pipeline --action trigger --pipeline-name deploy-to-azure

# 6. Scale production based on monitoring insights
azure_manage --action scale --resource-group myapp-prod-rg --config '{"scale_instances": 5}'
```

### Cost Optimization Workflow
```bash
# 1. Analyze current costs
azure_manage --action costs --resource-group myapp-prod-rg

# 2. Get optimization recommendations
azure_manage --action status --resource-group myapp-prod-rg

# 3. Apply optimizations through re-deployment
azure_deploy --project-path . --deployment-name myapp --environment production --config '{"sku": "B1"}'

# 4. Monitor cost impact
azure_manage --action costs --resource-group myapp-prod-rg
```

### Debugging Workflow
```bash
# 1. Check resource health
azure_manage --action status --resource-group myapp-prod-rg

# 2. Monitor performance metrics
azure_manage --action monitor --resource-group myapp-prod-rg

# 3. Stream logs for debugging
azure_manage --action logs --resource-group myapp-prod-rg --config '{"log_lines": 500}'

# 4. Restart if needed
azure_manage --action restart --resource-group myapp-prod-rg --resource-name myapp-prod-app
```

## 📝 Notes

- All tools support intelligent defaults based on project analysis
- Cost optimization is built into every operation
- Infrastructure as Code (Bicep) is automatically generated
- Environment-specific configurations are automatically applied
- All operations include rollback capabilities where applicable