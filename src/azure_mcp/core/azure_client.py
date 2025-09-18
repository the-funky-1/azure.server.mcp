"""Azure service client for managing Azure resources."""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta

from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.web import WebSiteManagementClient
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.sql import SqlManagementClient
from azure.mgmt.containerinstance import ContainerInstanceManagementClient
from azure.mgmt.keyvault import KeyVaultManagementClient
from azure.mgmt.monitor import MonitorManagementClient
from azure.mgmt.costmanagement import CostManagementClient
from azure.core.exceptions import ResourceNotFoundError, ResourceExistsError

from .auth import AzureAuthManager

logger = logging.getLogger(__name__)


class AzureServiceClient:
    """Client for managing Azure services and resources."""

    def __init__(self, auth_manager: AzureAuthManager):
        """Initialize the Azure service client."""
        self.auth_manager = auth_manager
        self.subscription_id = auth_manager.get_subscription_id()
        self.credential = auth_manager.get_credential()

        # Initialize management clients
        self.resource_client = ResourceManagementClient(
            self.credential, self.subscription_id
        )
        self.web_client = WebSiteManagementClient(
            self.credential, self.subscription_id
        )
        self.storage_client = StorageManagementClient(
            self.credential, self.subscription_id
        )
        self.sql_client = SqlManagementClient(
            self.credential, self.subscription_id
        )
        self.container_client = ContainerInstanceManagementClient(
            self.credential, self.subscription_id
        )
        self.keyvault_client = KeyVaultManagementClient(
            self.credential, self.subscription_id
        )
        self.monitor_client = MonitorManagementClient(
            self.credential, self.subscription_id
        )
        self.cost_client = CostManagementClient(
            self.credential
        )

    async def create_resource_group(
        self, name: str, location: str, tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create a resource group."""
        try:
            logger.info(f"Creating resource group: {name} in {location}")

            rg_params = {
                "location": location,
                "tags": tags or {}
            }

            rg = self.resource_client.resource_groups.create_or_update(
                name, rg_params
            )

            logger.info(f"Resource group {name} created successfully")
            return {
                "name": rg.name,
                "location": rg.location,
                "id": rg.id,
                "tags": rg.tags
            }

        except Exception as e:
            logger.error(f"Failed to create resource group {name}: {e}")
            raise

    async def create_app_service_plan(
        self,
        resource_group: str,
        name: str,
        location: str,
        sku: str = "F1",
        os_type: str = "Linux"
    ) -> Dict[str, Any]:
        """Create an App Service Plan."""
        try:
            logger.info(f"Creating App Service Plan: {name}")

            plan_params = {
                "location": location,
                "sku": {"name": sku, "tier": self._get_sku_tier(sku)},
                "kind": "linux" if os_type.lower() == "linux" else "windows",
                "reserved": os_type.lower() == "linux"
            }

            plan = self.web_client.app_service_plans.begin_create_or_update(
                resource_group, name, plan_params
            ).result()

            logger.info(f"App Service Plan {name} created successfully")
            return {
                "name": plan.name,
                "id": plan.id,
                "location": plan.location,
                "sku": plan.sku.name,
                "kind": plan.kind
            }

        except Exception as e:
            logger.error(f"Failed to create App Service Plan {name}: {e}")
            raise

    async def create_web_app(
        self,
        resource_group: str,
        name: str,
        app_service_plan_id: str,
        runtime_stack: str,
        app_settings: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create a Web App."""
        try:
            logger.info(f"Creating Web App: {name}")

            site_config = {
                "linux_fx_version": runtime_stack,
                "app_settings": [
                    {"name": k, "value": v} for k, v in (app_settings or {}).items()
                ]
            }

            web_app_params = {
                "location": self._get_location_from_resource_id(app_service_plan_id),
                "server_farm_id": app_service_plan_id,
                "site_config": site_config,
                "https_only": True
            }

            web_app = self.web_client.web_apps.begin_create_or_update(
                resource_group, name, web_app_params
            ).result()

            logger.info(f"Web App {name} created successfully")
            return {
                "name": web_app.name,
                "id": web_app.id,
                "default_host_name": web_app.default_host_name,
                "state": web_app.state,
                "https_only": web_app.https_only
            }

        except Exception as e:
            logger.error(f"Failed to create Web App {name}: {e}")
            raise

    async def create_storage_account(
        self,
        resource_group: str,
        name: str,
        location: str,
        sku: str = "Standard_LRS",
        kind: str = "StorageV2"
    ) -> Dict[str, Any]:
        """Create a Storage Account."""
        try:
            logger.info(f"Creating Storage Account: {name}")

            storage_params = {
                "sku": {"name": sku},
                "kind": kind,
                "location": location,
                "enable_https_traffic_only": True,
                "allow_blob_public_access": True,
                "minimum_tls_version": "TLS1_2"
            }

            storage_account = self.storage_client.storage_accounts.begin_create(
                resource_group, name, storage_params
            ).result()

            logger.info(f"Storage Account {name} created successfully")
            return {
                "name": storage_account.name,
                "id": storage_account.id,
                "location": storage_account.location,
                "primary_endpoints": storage_account.primary_endpoints
            }

        except Exception as e:
            logger.error(f"Failed to create Storage Account {name}: {e}")
            raise

    async def create_sql_server(
        self,
        resource_group: str,
        server_name: str,
        location: str,
        admin_login: str,
        admin_password: str
    ) -> Dict[str, Any]:
        """Create a SQL Server."""
        try:
            logger.info(f"Creating SQL Server: {server_name}")

            server_params = {
                "location": location,
                "administrator_login": admin_login,
                "administrator_login_password": admin_password,
                "version": "12.0"
            }

            server = self.sql_client.servers.begin_create_or_update(
                resource_group, server_name, server_params
            ).result()

            logger.info(f"SQL Server {server_name} created successfully")
            return {
                "name": server.name,
                "id": server.id,
                "location": server.location,
                "fully_qualified_domain_name": server.fully_qualified_domain_name
            }

        except Exception as e:
            logger.error(f"Failed to create SQL Server {server_name}: {e}")
            raise

    async def create_sql_database(
        self,
        resource_group: str,
        server_name: str,
        database_name: str,
        sku: str = "Basic"
    ) -> Dict[str, Any]:
        """Create a SQL Database."""
        try:
            logger.info(f"Creating SQL Database: {database_name}")

            db_params = {
                "location": await self._get_server_location(resource_group, server_name),
                "sku": {"name": sku}
            }

            database = self.sql_client.databases.begin_create_or_update(
                resource_group, server_name, database_name, db_params
            ).result()

            logger.info(f"SQL Database {database_name} created successfully")
            return {
                "name": database.name,
                "id": database.id,
                "status": database.status,
                "sku": database.sku.name
            }

        except Exception as e:
            logger.error(f"Failed to create SQL Database {database_name}: {e}")
            raise

    async def get_resource_group_status(self, resource_group: str) -> Dict[str, Any]:
        """Get the status of a resource group and its resources."""
        try:
            # Get resource group info
            rg = self.resource_client.resource_groups.get(resource_group)

            # Get all resources in the group
            resources = list(self.resource_client.resources.list_by_resource_group(
                resource_group
            ))

            # Categorize resources
            resource_summary = {}
            for resource in resources:
                resource_type = resource.type.split('/')[-1]
                if resource_type not in resource_summary:
                    resource_summary[resource_type] = []
                resource_summary[resource_type].append({
                    "name": resource.name,
                    "location": resource.location,
                    "id": resource.id
                })

            return {
                "resource_group": {
                    "name": rg.name,
                    "location": rg.location,
                    "tags": rg.tags,
                    "provisioning_state": rg.properties.provisioning_state
                },
                "resources": resource_summary,
                "total_resources": len(resources)
            }

        except ResourceNotFoundError:
            return {"error": f"Resource group {resource_group} not found"}
        except Exception as e:
            logger.error(f"Failed to get resource group status: {e}")
            raise

    async def get_cost_analysis(
        self,
        resource_group: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get cost analysis for a resource group."""
        try:
            logger.info(f"Getting cost analysis for {resource_group}")

            # Define time period
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)

            # Cost analysis query
            query_definition = {
                "type": "ActualCost",
                "timeframe": "Custom",
                "time_period": {
                    "from": start_date.strftime("%Y-%m-%dT00:00:00Z"),
                    "to": end_date.strftime("%Y-%m-%dT23:59:59Z")
                },
                "dataset": {
                    "granularity": "Daily",
                    "aggregation": {
                        "totalCost": {
                            "name": "PreTaxCost",
                            "function": "Sum"
                        }
                    },
                    "grouping": [
                        {
                            "type": "Dimension",
                            "name": "ResourceType"
                        }
                    ],
                    "filter": {
                        "dimensions": {
                            "name": "ResourceGroupName",
                            "operator": "In",
                            "values": [resource_group]
                        }
                    }
                }
            }

            scope = f"/subscriptions/{self.subscription_id}"
            result = self.cost_client.query.usage(scope, query_definition)

            # Process results
            total_cost = 0
            cost_by_resource_type = {}

            for row in result.rows:
                cost = float(row[0])
                resource_type = row[1]
                total_cost += cost

                if resource_type not in cost_by_resource_type:
                    cost_by_resource_type[resource_type] = 0
                cost_by_resource_type[resource_type] += cost

            return {
                "period": f"{days} days",
                "total_cost": round(total_cost, 2),
                "currency": "USD",
                "cost_by_resource_type": cost_by_resource_type,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            }

        except Exception as e:
            logger.error(f"Failed to get cost analysis: {e}")
            return {"error": f"Cost analysis failed: {str(e)}"}

    async def get_app_metrics(
        self,
        resource_group: str,
        app_name: str,
        hours: int = 24
    ) -> Dict[str, Any]:
        """Get metrics for a web app."""
        try:
            logger.info(f"Getting metrics for app {app_name}")

            # Get the web app resource ID
            web_app = self.web_client.web_apps.get(resource_group, app_name)
            resource_id = web_app.id

            # Define time period
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours)

            # Define metrics to retrieve
            metric_names = [
                "Requests",
                "BytesReceived",
                "BytesSent",
                "Http2xx",
                "Http4xx",
                "Http5xx",
                "ResponseTime",
                "CpuTime",
                "MemoryWorkingSet"
            ]

            metrics_data = {}

            for metric_name in metric_names:
                try:
                    metrics_response = self.monitor_client.metrics.list(
                        resource_uri=resource_id,
                        timespan=f"{start_time.isoformat()}/{end_time.isoformat()}",
                        interval="PT1H",
                        metricnames=metric_name,
                        aggregation="Average,Count,Total"
                    )

                    for metric in metrics_response.value:
                        if metric.timeseries:
                            values = []
                            for timeseries in metric.timeseries:
                                for data_point in timeseries.data:
                                    if data_point.average is not None:
                                        values.append(data_point.average)
                                    elif data_point.total is not None:
                                        values.append(data_point.total)
                                    elif data_point.count is not None:
                                        values.append(data_point.count)

                            if values:
                                metrics_data[metric_name] = {
                                    "average": sum(values) / len(values),
                                    "max": max(values),
                                    "min": min(values),
                                    "unit": metric.unit.value if metric.unit else "Count"
                                }

                except Exception as e:
                    logger.warning(f"Failed to get metric {metric_name}: {e}")

            return {
                "app_name": app_name,
                "resource_group": resource_group,
                "period_hours": hours,
                "metrics": metrics_data,
                "timestamp": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"Failed to get app metrics: {e}")
            return {"error": f"Metrics retrieval failed: {str(e)}"}

    # Helper methods
    def _get_sku_tier(self, sku: str) -> str:
        """Map SKU name to tier."""
        sku_tiers = {
            "F1": "Free",
            "D1": "Shared",
            "B1": "Basic",
            "B2": "Basic",
            "B3": "Basic",
            "S1": "Standard",
            "S2": "Standard",
            "S3": "Standard",
            "P1": "Premium",
            "P2": "Premium",
            "P3": "Premium"
        }
        return sku_tiers.get(sku, "Standard")

    def _get_location_from_resource_id(self, resource_id: str) -> str:
        """Extract location from resource ID (simplified)."""
        # In a real implementation, you'd query the resource
        return "East US"

    async def _get_server_location(self, resource_group: str, server_name: str) -> str:
        """Get the location of a SQL server."""
        try:
            server = self.sql_client.servers.get(resource_group, server_name)
            return server.location
        except Exception:
            return "East US"  # Default fallback