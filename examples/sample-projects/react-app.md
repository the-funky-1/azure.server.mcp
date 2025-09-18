# Sample React App Deployment

This example shows how to deploy a React application using Azure MCP.

## Project Structure

```
my-react-app/
├── package.json          # Contains React dependencies
├── src/
│   ├── App.js           # Main React component
│   └── index.js         # Entry point
├── public/
│   └── index.html       # HTML template
├── azure-mcp.toml       # Azure MCP configuration (optional)
└── build/               # Build output (generated)
```

## Deployment Commands

### Basic Deployment (Auto-detection)

```python
# MCP Tool Call
{
    "tool": "azure_deploy",
    "arguments": {
        "project_path": "./my-react-app",
        "deployment_name": "my-portfolio",
        "environment": "production"
    }
}
```

**Result**:
- ✅ Automatically detects React project
- 🏗️ Creates Static Web App with CDN
- 🔒 Configures HTTPS with custom domain support
- 💰 Optimizes for cost (Free tier for dev, CDN for production)

### Custom Configuration

```python
# MCP Tool Call with custom domain and CDN
{
    "tool": "azure_deploy",
    "arguments": {
        "project_path": "./my-react-app",
        "deployment_name": "portfolio-site",
        "environment": "production",
        "config": {
            "custom_domain": "portfolio.example.com",
            "enable_cdn": true,
            "region": "westus2"
        }
    }
}
```

## Generated Azure Resources

### Development Environment
- 📦 Static Web App (Free tier)
- 🔒 SSL certificate (automatic)
- 📍 Single region deployment

### Production Environment
- 📦 Static Web App (Standard tier)
- 🌐 Azure CDN for global distribution
- 🔒 SSL certificate with custom domain
- 📊 Application Insights for monitoring

## Configuration File (azure-mcp.toml)

```toml
[project]
name = "portfolio"
type = "react"

[environments.dev]
region = "eastus"
enable_cdn = false
custom_domain = false

[environments.production]
region = "eastus"
enable_cdn = true
custom_domain = "portfolio.example.com"
enable_monitoring = true
```

## Build Configuration

The Azure MCP automatically detects standard React build configuration:

- **Build Command**: `npm run build`
- **Output Directory**: `build/`
- **Install Command**: `npm install`

## Estimated Costs

| Environment | Monthly Cost | Features |
|-------------|--------------|----------|
| Development | $0 | Free tier, HTTPS |
| Production | ~$15-25 | CDN, custom domain, monitoring |

## CI/CD Pipeline

Generate a complete CI/CD pipeline:

```python
{
    "tool": "azure_pipeline",
    "arguments": {
        "action": "create",
        "project_path": "./my-react-app",
        "pipeline_name": "react-cicd",
        "config": {
            "triggers": ["main", "develop"],
            "environments": ["staging", "production"],
            "tests": true,
            "security_scan": true
        }
    }
}
```

This creates:
- 🔄 Automated builds on push
- 🧪 Test execution with coverage
- 🔒 Security vulnerability scanning
- 🚀 Multi-environment deployment