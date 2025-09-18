"""Azure deployment tool for intelligent project deployment."""

import asyncio
import json
import logging
import os
import secrets
import string
from pathlib import Path
from typing import Dict, Any, Optional

from ..core.azure_client import AzureServiceClient
from ..core.project_analyzer import ProjectAnalyzer
from ..templates.bicep_generator import BicepGenerator
from ..intelligence.cost_optimizer import CostOptimizer
from ..utils.naming import generate_resource_names

logger = logging.getLogger(__name__)


class DeployTool:
    """Tool for deploying applications to Azure with intelligent configuration."""

    def __init__(self, azure_client: AzureServiceClient, project_analyzer: ProjectAnalyzer):
        """Initialize the deploy tool."""
        self.azure_client = azure_client
        self.project_analyzer = project_analyzer
        self.bicep_generator = BicepGenerator()
        self.cost_optimizer = CostOptimizer()

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the deployment."""
        try:
            # Extract arguments
            project_path = arguments["project_path"]
            deployment_name = arguments["deployment_name"]
            environment = arguments["environment"]
            config_overrides = arguments.get("config", {})

            logger.info(f"Starting deployment: {deployment_name} ({environment})")

            # Analyze project
            project_analysis = await self.project_analyzer.analyze_project(project_path)

            # Apply configuration overrides
            deployment_config = project_analysis["deployment_config"]
            if config_overrides:
                deployment_config = self._apply_config_overrides(deployment_config, config_overrides)

            # Check if this is just an estimate
            if config_overrides.get("estimate_only", False):
                return await self._generate_cost_estimate(deployment_config, environment, deployment_name)

            # Generate resource names
            resource_names = generate_resource_names(deployment_name, environment)

            # Create deployment plan
            deployment_plan = await self._create_deployment_plan(
                deployment_config, environment, resource_names, config_overrides
            )

            # Execute deployment
            deployment_result = await self._execute_deployment(deployment_plan)

            # Generate Bicep templates for IaC
            await self._generate_bicep_templates(deployment_plan, project_path)

            # Return deployment summary
            return self._format_deployment_result(deployment_result, deployment_plan, project_analysis)

        except Exception as e:
            logger.error(f"Deployment failed: {e}", exc_info=True)
            return f"❌ Deployment failed: {str(e)}"

    def _apply_config_overrides(self, deployment_config: Dict[str, Any], overrides: Dict[str, Any]) -> Dict[str, Any]:
        """Apply configuration overrides to deployment config."""
        config = deployment_config.copy()

        # Apply global overrides
        for key, value in overrides.items():
            if key in ["region", "resource_group", "project_type"]:
                config[key] = value

        return config

    async def _generate_cost_estimate(self, deployment_config: Dict[str, Any], environment: str, deployment_name: str) -> str:
        """Generate intelligent cost estimate with optimizations."""

        # Get intelligent cost analysis
        cost_analysis = self.cost_optimizer.analyze_deployment_costs(deployment_config, environment)

        base_cost = cost_analysis["base_cost"]
        optimized_cost = cost_analysis["optimized_cost"]
        recommendations = cost_analysis["recommendations"]
        alerts = cost_analysis["cost_alerts"]

        result = f"""💰 **Cost Analysis for {deployment_name} ({environment.upper()})**

🔍 **Base Configuration Cost**: ${base_cost['monthly_total']}/month
✨ **Optimized Cost**: ${optimized_cost['monthly_total']}/month
💰 **Potential Savings**: ${optimized_cost['savings']}/month ({optimized_cost['savings_percentage']}%)

📊 **Cost Breakdown**:
"""
        for service, cost in base_cost['breakdown'].items():
            optimized_service_cost = optimized_cost['breakdown'].get(service, cost)
            if cost != optimized_service_cost:
                result += f"├── {service}: ${cost:.2f} → ${optimized_service_cost:.2f}/month 💚\n"
            else:
                result += f"├── {service}: ${cost:.2f}/month\n"

        result += f"\n🎯 **Optimization Recommendations**:\n"
        for i, rec in enumerate(recommendations, 1):
            result += f"{i}. {rec}\n"

        if alerts:
            result += f"\n⚠️ **Cost Alerts**:\n"
            for alert in alerts:
                result += f"• {alert}\n"

        # Service configuration details
        env_config = deployment_config["environment_configs"][environment]
        result += f"\n📋 **Configuration Details**:\n"
        result += f"├── Service Type: {deployment_config['service_type']}\n"
        result += f"├── SKU: {env_config.get('sku', 'F1')}\n"
        result += f"├── Instances: {env_config.get('instances', 1)}\n"

        if "database" in deployment_config:
            result += f"├── Database: {env_config.get('database_tier', 'Basic')}\n"

        result += f"├── Storage: {env_config.get('storage_tier', 'Standard_LRS')}\n"
        result += f"├── CDN: {'Enabled' if env_config.get('enable_cdn') else 'Disabled'}\n"
        result += f"└── Monitoring: {'Enabled' if env_config.get('enable_monitoring') else 'Disabled'}\n"

        result += f"\n💡 **Next Steps**:\n"
        result += f"├── Deploy with: azure_deploy --project-path . --deployment-name {deployment_name} --environment {environment}\n"
        result += f"├── Apply optimizations during deployment by updating configuration\n"
        result += f"└── Set up cost monitoring alerts in Azure portal\n"

        return result

    async def _create_deployment_plan(
        self,
        deployment_config: Dict[str, Any],
        environment: str,
        resource_names: Dict[str, str],
        config_overrides: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a detailed deployment plan."""

        env_config = deployment_config["environment_configs"][environment]
        service_type = deployment_config["service_type"]

        # Base deployment plan
        plan = {
            "environment": environment,
            "service_type": service_type,
            "resource_names": resource_names,
            "location": config_overrides.get("region", "East US"),
            "resources": [],
            "configuration": env_config
        }

        # Resource Group
        plan["resources"].append({
            "type": "resource_group",
            "name": resource_names["resource_group"],
            "location": plan["location"],
            "tags": {
                "Environment": environment,
                "Project": resource_names["base_name"],
                "ManagedBy": "AzureMCP"
            }
        })

        # App Service Plan and Web App
        if service_type == "app_service":
            plan["resources"].extend([
                {
                    "type": "app_service_plan",
                    "name": resource_names["app_service_plan"],
                    "sku": env_config["sku"],
                    "location": plan["location"]
                },
                {
                    "type": "web_app",
                    "name": resource_names["web_app"],
                    "runtime": deployment_config["runtime_stack"],
                    "app_settings": self._generate_app_settings(deployment_config, resource_names)
                }
            ])

        # Static Web App
        elif service_type == "static_web_app":
            plan["resources"].append({
                "type": "static_web_app",
                "name": resource_names["static_web_app"],
                "location": plan["location"],
                "build_config": deployment_config["build_config"]
            })

        # Storage Account
        if "storage" in deployment_config or service_type == "static_web_app":
            plan["resources"].append({
                "type": "storage_account",
                "name": resource_names["storage_account"],
                "sku": env_config.get("storage_tier", "Standard_LRS"),
                "location": plan["location"]
            })

        # Database
        if "database" in deployment_config:
            db_config = deployment_config["database"]

            if db_config["type"] in ["postgresql", "mysql", "sqlserver"]:
                # Generate secure password
                db_password = self._generate_secure_password()

                plan["resources"].extend([
                    {
                        "type": "sql_server",
                        "name": resource_names["sql_server"],
                        "admin_login": "azureadmin",
                        "admin_password": db_password,
                        "location": plan["location"]
                    },
                    {
                        "type": "sql_database",
                        "name": db_config["name"],
                        "server": resource_names["sql_server"],
                        "sku": env_config.get("database_tier", "Basic")
                    }
                ])

        return plan

    def _generate_app_settings(self, deployment_config: Dict[str, Any], resource_names: Dict[str, str]) -> Dict[str, str]:
        """Generate app settings for the web application."""
        settings = {}

        # Database connection string
        if "database" in deployment_config:
            db_config = deployment_config["database"]
            if db_config["type"] == "postgresql":
                settings["DATABASE_URL"] = f"postgresql://azureadmin:{{password}}@{resource_names['sql_server']}.database.windows.net:1433/{db_config['name']}"
            elif db_config["type"] == "sqlserver":
                settings["CONNECTION_STRING"] = f"Server=tcp:{resource_names['sql_server']}.database.windows.net,1433;Initial Catalog={db_config['name']};Persist Security Info=False;User ID=azureadmin;Password={{password}};MultipleActiveResultSets=False;Encrypt=True;TrustServerCertificate=False;Connection Timeout=30;"

        # Storage connection
        if "storage" in deployment_config:
            settings["AZURE_STORAGE_ACCOUNT"] = resource_names["storage_account"]

        # Environment-specific settings
        settings["ENVIRONMENT"] = deployment_config.get("environment", "production")
        settings["WEBSITES_ENABLE_APP_SERVICE_STORAGE"] = "false"

        return settings

    def _generate_secure_password(self) -> str:
        """Generate a secure password for database."""
        # Generate a 16-character password with letters, digits, and symbols
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(16))

    async def _execute_deployment(self, deployment_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the deployment plan."""
        results = {}
        location = deployment_plan["location"]

        try:
            logger.info("Executing deployment plan...")

            # Create resources in order
            for resource in deployment_plan["resources"]:
                resource_type = resource["type"]
                logger.info(f"Creating {resource_type}: {resource['name']}")

                if resource_type == "resource_group":
                    result = await self.azure_client.create_resource_group(
                        resource["name"],
                        location,
                        resource.get("tags", {})
                    )
                    results[resource_type] = result

                elif resource_type == "app_service_plan":
                    result = await self.azure_client.create_app_service_plan(
                        deployment_plan["resource_names"]["resource_group"],
                        resource["name"],
                        location,
                        resource["sku"]
                    )
                    results[resource_type] = result

                elif resource_type == "web_app":
                    result = await self.azure_client.create_web_app(
                        deployment_plan["resource_names"]["resource_group"],
                        resource["name"],
                        results["app_service_plan"]["id"],
                        resource["runtime"],
                        resource.get("app_settings", {})
                    )
                    results[resource_type] = result

                elif resource_type == "storage_account":
                    result = await self.azure_client.create_storage_account(
                        deployment_plan["resource_names"]["resource_group"],
                        resource["name"],
                        location,
                        resource.get("sku", "Standard_LRS")
                    )
                    results[resource_type] = result

                elif resource_type == "sql_server":
                    result = await self.azure_client.create_sql_server(
                        deployment_plan["resource_names"]["resource_group"],
                        resource["name"],
                        location,
                        resource["admin_login"],
                        resource["admin_password"]
                    )
                    results[resource_type] = result

                elif resource_type == "sql_database":
                    result = await self.azure_client.create_sql_database(
                        deployment_plan["resource_names"]["resource_group"],
                        resource["server"],
                        resource["name"],
                        resource.get("sku", "Basic")
                    )
                    results[resource_type] = result

            logger.info("Deployment completed successfully")
            return results

        except Exception as e:
            logger.error(f"Deployment execution failed: {e}")
            raise

    async def _generate_bicep_templates(self, deployment_plan: Dict[str, Any], project_path: str) -> None:
        """Generate Bicep templates for Infrastructure as Code."""
        try:
            templates_dir = Path(project_path) / "deployments"
            templates_dir.mkdir(exist_ok=True)

            # Generate main Bicep template
            bicep_template = self.bicep_generator.generate_main_template(deployment_plan)

            with open(templates_dir / "main.bicep", "w") as f:
                f.write(bicep_template)

            # Generate parameters file for the environment
            parameters = self.bicep_generator.generate_parameters(deployment_plan)
            env = deployment_plan["environment"]

            with open(templates_dir / f"parameters.{env}.json", "w") as f:
                json.dump(parameters, f, indent=2)

            logger.info(f"Bicep templates generated in {templates_dir}")

        except Exception as e:
            logger.warning(f"Failed to generate Bicep templates: {e}")

    def _format_deployment_result(
        self,
        deployment_result: Dict[str, Any],
        deployment_plan: Dict[str, Any],
        project_analysis: Dict[str, Any]
    ) -> str:
        """Format the deployment result for display."""

        result = f"""✅ **Deployment Successful!**

🎯 **Project**: {deployment_plan['resource_names']['base_name']} ({deployment_plan['environment'].upper()})
📁 **Type**: {project_analysis['project_type']}
🌍 **Region**: {deployment_plan['location']}

🏗️ **Resources Created**:
"""

        # Resource Group
        if "resource_group" in deployment_result:
            rg = deployment_result["resource_group"]
            result += f"├── Resource Group: {rg['name']}\n"

        # Web App
        if "web_app" in deployment_result:
            app = deployment_result["web_app"]
            result += f"├── Web App: {app['name']}\n"
            result += f"│   └── URL: https://{app['default_host_name']}\n"

        # App Service Plan
        if "app_service_plan" in deployment_result:
            plan = deployment_result["app_service_plan"]
            result += f"├── App Service Plan: {plan['name']} ({plan['sku']})\n"

        # Database
        if "sql_server" in deployment_result:
            server = deployment_result["sql_server"]
            result += f"├── SQL Server: {server['name']}\n"
            if "sql_database" in deployment_result:
                db = deployment_result["sql_database"]
                result += f"│   └── Database: {db['name']}\n"

        # Storage
        if "storage_account" in deployment_result:
            storage = deployment_result["storage_account"]
            result += f"└── Storage Account: {storage['name']}\n"

        # Next steps
        result += f"\n📋 **Next Steps**:\n"
        result += f"├── Configure your CI/CD pipeline\n"
        result += f"├── Set up custom domain (if needed)\n"
        result += f"├── Review generated Bicep templates in /deployments\n"
        result += f"└── Monitor application performance\n"

        # Cost information
        cost_estimate = self.project_analyzer.get_cost_estimate(
            project_analysis["deployment_config"],
            deployment_plan["environment"]
        )
        result += f"\n💰 **Estimated Monthly Cost**: ${cost_estimate['monthly_estimate']} USD\n"

        result += f"\n🔧 **Management Commands**:\n"
        result += f"├── Monitor: Use azure_manage tool with resource_group '{deployment_plan['resource_names']['resource_group']}'\n"
        result += f"├── Scale: Update instance count or SKU as needed\n"
        result += f"└── Logs: Check application logs for troubleshooting\n"

        return result