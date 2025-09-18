# Sample Node.js API Deployment

This example shows how to deploy a Node.js REST API using Azure MCP.

## Project Structure

```
my-node-api/
├── package.json          # Express.js dependencies
├── server.js            # Main server file
├── routes/
│   ├── auth.js          # Authentication routes
│   └── users.js         # User management routes
├── models/
│   └── user.js          # Data models
├── azure-mcp.toml       # Azure MCP configuration
└── .env.example         # Environment variables template
```

## Deployment Commands

### Full-Stack API with Database

```python
# MCP Tool Call
{
    "tool": "azure_deploy",
    "arguments": {
        "project_path": "./my-node-api",
        "deployment_name": "user-api",
        "environment": "production",
        "config": {
            "database": "postgresql",
            "enable_redis": true,
            "scaling": "auto"
        }
    }
}
```

**Result**:
- 🚀 App Service with Node.js runtime
- 🗃️ PostgreSQL database (managed)
- ⚡ Redis cache for sessions
- 📊 Application Insights monitoring
- 🔒 Key Vault for secrets management

### Development Environment

```python
# Lightweight dev deployment
{
    "tool": "azure_deploy",
    "arguments": {
        "project_path": "./my-node-api",
        "deployment_name": "api-dev",
        "environment": "dev"
    }
}
```

## Generated Azure Resources

### Development Environment
- 📦 App Service (Free tier)
- 📁 SQLite database (file-based)
- 🔒 Basic SSL (automatic)

### Production Environment
- 📦 App Service (Standard tier, auto-scaling)
- 🗃️ Azure Database for PostgreSQL
- ⚡ Azure Cache for Redis
- 🔐 Azure Key Vault
- 📊 Application Insights
- 🔒 SSL certificate

## Configuration File (azure-mcp.toml)

```toml
[project]
name = "user-api"
type = "nodejs"
database = "postgresql"

[environments.dev]
region = "eastus"
sku = "F1"  # Free tier
database = false  # Use SQLite for dev
redis = false
enable_monitoring = false

[environments.staging]
region = "eastus"
sku = "B1"  # Basic tier
database = "postgresql"
redis = false
enable_monitoring = true

[environments.production]
region = "eastus"
sku = "S1"  # Standard tier
instances = 2
database = "postgresql"
redis = true
enable_monitoring = true
scaling = "auto"

[security]
enable_managed_identity = true
key_vault_integration = true
```

## Application Settings

The Azure MCP automatically configures environment variables:

```javascript
// Automatically injected by Azure MCP
const config = {
  port: process.env.PORT || 3000,
  database: process.env.DATABASE_URL,
  redis: process.env.REDIS_URL,
  jwtSecret: process.env.JWT_SECRET  // From Key Vault
};
```

## Database Integration

```javascript
// Example: PostgreSQL connection (auto-configured)
const { Pool } = require('pg');

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.NODE_ENV === 'production' ? { rejectUnauthorized: false } : false
});
```

## Estimated Costs

| Environment | Monthly Cost | Resources |
|-------------|--------------|-----------|
| Development | $0 | Free App Service, SQLite |
| Staging | ~$40 | Basic App Service, PostgreSQL Basic |
| Production | ~$120 | Standard App Service (2 instances), PostgreSQL Standard, Redis |

## Performance Features

### Auto-Scaling Configuration

```toml
[environments.production.scaling]
min_instances = 1
max_instances = 5
cpu_threshold = 70
memory_threshold = 80
scale_out_cooldown = "5m"
scale_in_cooldown = "10m"
```

### Caching Strategy

```javascript
// Redis caching (auto-configured when enabled)
const redis = require('redis');
const client = redis.createClient(process.env.REDIS_URL);

// Cache user data
app.get('/api/users/:id', async (req, res) => {
  const cacheKey = `user:${req.params.id}`;

  // Try cache first
  const cached = await client.get(cacheKey);
  if (cached) {
    return res.json(JSON.parse(cached));
  }

  // Fetch from database
  const user = await getUserFromDB(req.params.id);

  // Cache for 1 hour
  await client.setex(cacheKey, 3600, JSON.stringify(user));
  res.json(user);
});
```

## Security Features

### Managed Identity Integration

```javascript
// Automatic Key Vault access with Managed Identity
const { DefaultAzureCredential } = require('@azure/identity');
const { SecretClient } = require('@azure/keyvault-secrets');

const credential = new DefaultAzureCredential();
const vaultName = process.env.KEY_VAULT_NAME;
const url = `https://${vaultName}.vault.azure.net`;

const client = new SecretClient(url, credential);

// Get JWT secret from Key Vault
const jwtSecret = await client.getSecret('jwt-secret');
```

## Monitoring and Logging

```javascript
// Application Insights (auto-configured)
const appInsights = require('applicationinsights');
appInsights.setup(process.env.APPINSIGHTS_INSTRUMENTATIONKEY);
appInsights.start();

// Custom telemetry
appInsights.defaultClient.trackEvent({
  name: 'UserLogin',
  properties: { userId: user.id, loginMethod: 'email' }
});
```

## CI/CD Pipeline

```python
{
    "tool": "azure_pipeline",
    "arguments": {
        "action": "create",
        "project_path": "./my-node-api",
        "pipeline_name": "api-cicd",
        "config": {
            "triggers": ["main"],
            "environments": ["staging", "production"],
            "tests": true,
            "security_scan": true,
            "code_quality": true,
            "approval_required": true
        }
    }
}
```

Pipeline features:
- 🧪 Jest unit tests with coverage
- 🔒 npm audit security scanning
- 📊 ESLint code quality checks
- 🚀 Blue-green deployment
- ✅ Production approval gates