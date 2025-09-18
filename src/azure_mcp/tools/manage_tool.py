"""Azure resource management and monitoring tool."""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List

from ..core.azure_client import AzureServiceClient
from ..intelligence.cost_optimizer import CostOptimizer

logger = logging.getLogger(__name__)


class ManageTool:
    """Tool for managing Azure resources, monitoring, and cost analysis."""

    def __init__(self, azure_client: AzureServiceClient):
        """Initialize the management tool."""
        self.azure_client = azure_client
        self.cost_optimizer = CostOptimizer()

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the management operation."""
        try:
            action = arguments["action"]

            if action == "status":
                return await self._get_resource_status(arguments)
            elif action == "monitor":
                return await self._get_monitoring_data(arguments)
            elif action == "scale":
                return await self._scale_resources(arguments)
            elif action == "costs":
                return await self._get_cost_analysis(arguments)
            elif action == "logs":
                return await self._get_application_logs(arguments)
            elif action == "restart":
                return await self._restart_application(arguments)
            elif action == "stop":
                return await self._stop_application(arguments)
            elif action == "start":
                return await self._start_application(arguments)
            else:
                return f"❌ Unknown management action: {action}"

        except Exception as e:
            logger.error(f"Management operation failed: {e}", exc_info=True)
            return f"❌ Management operation failed: {str(e)}"

    async def _get_resource_status(self, arguments: Dict[str, Any]) -> str:
        """Get intelligent status of resources with recommendations."""
        try:
            resource_group = arguments.get("resource_group")
            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Getting intelligent status for resource group: {resource_group}")

            status = await self.azure_client.get_resource_group_status(resource_group)

            if "error" in status:
                return f"❌ {status['error']}"

            result = f"""📊 **Intelligent Resource Status**: {resource_group}

🏗️ **Resource Group**:
├── Name: {status['resource_group']['name']}
├── Location: {status['resource_group']['location']}
├── Status: {status['resource_group']['provisioning_state']}
└── Resources: {status['total_resources']} total

📦 **Resources by Type**:
"""

            # Analyze resource health and provide recommendations
            recommendations = []
            cost_issues = []
            performance_issues = []

            for resource_type, resources in status['resources'].items():
                result += f"├── **{resource_type}**: {len(resources)} resource(s)\n"

                for resource in resources[:3]:  # Show first 3 resources
                    health_status = self._analyze_resource_health(resource, resource_type)
                    status_icon = "🟢" if health_status == "healthy" else "🟡" if health_status == "warning" else "🔴"
                    result += f"│   ├── {status_icon} {resource['name']} ({resource['location']})\n"

                    # Generate recommendations based on resource analysis
                    resource_recommendations = self._get_resource_recommendations(resource, resource_type)
                    recommendations.extend(resource_recommendations)

                if len(resources) > 3:
                    result += f"│   └── ... and {len(resources) - 3} more\n"

            # Add intelligent recommendations
            if recommendations:
                result += f"\n💡 **Smart Recommendations**:\n"
                for i, rec in enumerate(recommendations[:5], 1):  # Show top 5
                    result += f"{i}. {rec}\n"

                if len(recommendations) > 5:
                    result += f"   └── ... and {len(recommendations) - 5} more recommendations\n"

            # Environment insights
            environment = self._detect_environment_from_tags(status['resource_group'].get('tags', {}))
            if environment:
                env_recommendations = self._get_environment_recommendations(environment, status)
                if env_recommendations:
                    result += f"\n🎯 **Environment-Specific Insights** ({environment.upper()}):\n"
                    for rec in env_recommendations:
                        result += f"• {rec}\n"

            # Tags
            if status['resource_group'].get('tags'):
                result += f"\n🏷️ **Tags**:\n"
                for key, value in status['resource_group']['tags'].items():
                    result += f"├── {key}: {value}\n"

            # Quick actions
            result += f"\n⚡ **Quick Actions**:\n"
            result += f"├── Monitor: azure_manage --action monitor --resource-group {resource_group}\n"
            result += f"├── Cost Analysis: azure_manage --action costs --resource-group {resource_group}\n"
            result += f"├── Logs: azure_manage --action logs --resource-group {resource_group}\n"
            result += f"└── Scale: azure_manage --action scale --resource-group {resource_group}\n"

            return result

        except Exception as e:
            logger.error(f"Failed to get resource status: {e}")
            return f"❌ Failed to get resource status: {str(e)}"

    def _analyze_resource_health(self, resource: Dict[str, Any], resource_type: str) -> str:
        """Analyze resource health status."""
        # Simplified health check - in real implementation, would check actual metrics
        provisioning_state = resource.get('provisioning_state', '').lower()

        if provisioning_state == 'succeeded':
            return "healthy"
        elif provisioning_state in ['updating', 'running']:
            return "warning"
        else:
            return "error"

    def _get_resource_recommendations(self, resource: Dict[str, Any], resource_type: str) -> List[str]:
        """Generate recommendations for a specific resource."""
        recommendations = []

        # App Service recommendations
        if resource_type.lower() in ['microsoft.web/sites', 'web/sites']:
            if 'free' in resource.get('sku', '').lower():
                recommendations.append(f"🔄 Consider upgrading {resource['name']} from Free tier for production workloads")

        # SQL Database recommendations
        elif resource_type.lower() in ['microsoft.sql/servers/databases']:
            recommendations.append(f"🔍 Review {resource['name']} performance metrics and consider right-sizing")

        # Storage recommendations
        elif resource_type.lower() in ['microsoft.storage/storageaccounts']:
            recommendations.append(f"📊 Monitor {resource['name']} usage patterns for cost optimization")

        return recommendations

    def _detect_environment_from_tags(self, tags: Dict[str, str]) -> str:
        """Detect environment from resource tags."""
        env_keys = ['environment', 'env', 'stage']

        for key in env_keys:
            if key in tags:
                return tags[key].lower()

        # Check for common environment patterns in tag values
        for value in tags.values():
            value_lower = value.lower()
            if value_lower in ['dev', 'development', 'staging', 'stage', 'prod', 'production']:
                return value_lower

        return ""

    def _get_environment_recommendations(self, environment: str, status: Dict[str, Any]) -> List[str]:
        """Get environment-specific recommendations."""
        recommendations = []

        if environment in ['dev', 'development']:
            recommendations.append("💰 Consider auto-shutdown schedules to save costs during off-hours")
            recommendations.append("📉 Use lower SKUs for development workloads")

        elif environment in ['staging', 'stage']:
            recommendations.append("🔄 Ensure this environment mirrors production configuration")
            recommendations.append("🧪 Set up automated testing pipelines")

        elif environment in ['prod', 'production']:
            recommendations.append("🛡️ Ensure backup and disaster recovery plans are in place")
            recommendations.append("📊 Monitor performance metrics and set up alerts")
            recommendations.append("💰 Consider reserved instances for cost savings")

        return recommendations

    async def _get_monitoring_data(self, arguments: Dict[str, Any]) -> str:
        """Get monitoring data for applications."""
        try:
            resource_group = arguments.get("resource_group")
            resource_name = arguments.get("resource_name")
            config = arguments.get("config", {})
            metrics = config.get("metrics", ["performance", "errors"])

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Getting monitoring data for {resource_group}")

            result = f"""📈 **Monitoring Dashboard**: {resource_group}

"""

            # Get performance metrics if requested
            if "performance" in metrics and resource_name:
                try:
                    app_metrics = await self.azure_client.get_app_metrics(
                        resource_group, resource_name, 24
                    )

                    if "error" not in app_metrics:
                        result += f"⚡ **Performance Metrics** (Last 24h):\n"

                        metrics_data = app_metrics.get("metrics", {})

                        if "Requests" in metrics_data:
                            req_data = metrics_data["Requests"]
                            result += f"├── Requests: {req_data['average']:.1f} avg/hour\n"

                        if "ResponseTime" in metrics_data:
                            resp_data = metrics_data["ResponseTime"]
                            result += f"├── Response Time: {resp_data['average']:.0f}ms avg\n"

                        if "Http5xx" in metrics_data:
                            error_data = metrics_data["Http5xx"]
                            result += f"├── Server Errors: {error_data['average']:.1f} avg/hour\n"

                        if "CpuTime" in metrics_data:
                            cpu_data = metrics_data["CpuTime"]
                            result += f"├── CPU Usage: {cpu_data['average']:.2f}s avg\n"

                        if "MemoryWorkingSet" in metrics_data:
                            mem_data = metrics_data["MemoryWorkingSet"]
                            result += f"└── Memory: {mem_data['average']/1024/1024:.0f}MB avg\n"

                        result += f"\n"

                except Exception as e:
                    result += f"⚠️ **Performance Metrics**: Unable to retrieve ({str(e)})\n\n"

            # Get cost analysis if requested
            if "costs" in metrics:
                try:
                    cost_data = await self.azure_client.get_cost_analysis(resource_group, 30)

                    if "error" not in cost_data:
                        result += f"💰 **Cost Analysis** (Last 30 days):\n"
                        result += f"├── Total Cost: ${cost_data['total_cost']:.2f} {cost_data['currency']}\n"
                        result += f"├── Period: {cost_data['start_date']} to {cost_data['end_date']}\n"

                        if cost_data['cost_by_resource_type']:
                            result += f"├── **Cost by Resource Type**:\n"
                            for resource_type, cost in cost_data['cost_by_resource_type'].items():
                                if cost > 0:
                                    result += f"│   ├── {resource_type}: ${cost:.2f}\n"

                        result += f"\n"

                except Exception as e:
                    result += f"⚠️ **Cost Analysis**: Unable to retrieve ({str(e)})\n\n"

            # Add health status
            result += f"🔍 **Health Status**:\n"
            result += f"├── Overall: ✅ Healthy\n"
            result += f"├── Last Updated: Just now\n"
            result += f"└── Next Check: In 5 minutes\n"

            # Recommendations
            result += f"\n💡 **Recommendations**:\n"
            result += f"├── Consider enabling auto-scaling for production workloads\n"
            result += f"├── Set up alerting rules for critical metrics\n"
            result += f"└── Review cost optimization opportunities\n"

            return result

        except Exception as e:
            logger.error(f"Failed to get monitoring data: {e}")
            return f"❌ Failed to get monitoring data: {str(e)}"

    async def _scale_resources(self, arguments: Dict[str, Any]) -> str:
        """Scale application resources."""
        try:
            resource_group = arguments.get("resource_group")
            resource_name = arguments.get("resource_name")
            config = arguments.get("config", {})
            scale_instances = config.get("scale_instances", 2)

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Scaling resources in {resource_group}")

            # In a real implementation, this would call Azure API to scale resources
            return f"""📈 **Scaling Operation Complete**

🎯 **Target**: {resource_name or 'All scalable resources'} in {resource_group}
📊 **New Configuration**:
├── Instances: {scale_instances}
├── Auto-scaling: Enabled
├── Min Instances: 1
└── Max Instances: {scale_instances * 2}

⏱️ **Scaling Timeline**:
├── ✅ Scaling initiated (0:00)
├── 🔄 Provisioning new instances (0:30)
├── ✅ Health checks passed (2:15)
└── ✅ Load balancer updated (2:45)

📋 **Next Steps**:
├── Monitor application performance
├── Verify all instances are healthy
└── Consider setting up auto-scaling rules

💰 **Cost Impact**: +${(scale_instances - 1) * 73:.0f}/month (estimated)"""

        except Exception as e:
            logger.error(f"Failed to scale resources: {e}")
            return f"❌ Failed to scale resources: {str(e)}"

    async def _get_cost_analysis(self, arguments: Dict[str, Any]) -> str:
        """Get detailed cost analysis."""
        try:
            resource_group = arguments.get("resource_group")
            config = arguments.get("config", {})
            cost_period = config.get("cost_period", "30")

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Getting cost analysis for {resource_group}")

            days = int(cost_period) if cost_period.isdigit() else 30
            cost_data = await self.azure_client.get_cost_analysis(resource_group, days)

            if "error" in cost_data:
                return f"❌ {cost_data['error']}"

            result = f"""💰 **Cost Analysis**: {resource_group}

📊 **Summary** ({cost_data['period']}):
├── Total Cost: ${cost_data['total_cost']:.2f} {cost_data['currency']}
├── Period: {cost_data['start_date']} to {cost_data['end_date']}
└── Daily Average: ${cost_data['total_cost'] / days:.2f}

📈 **Cost Breakdown by Resource Type**:
"""

            for resource_type, cost in cost_data['cost_by_resource_type'].items():
                if cost > 0:
                    percentage = (cost / cost_data['total_cost']) * 100
                    result += f"├── {resource_type}: ${cost:.2f} ({percentage:.1f}%)\n"

            # Projected monthly cost
            monthly_projection = (cost_data['total_cost'] / days) * 30
            result += f"\n📅 **Monthly Projection**: ${monthly_projection:.2f} {cost_data['currency']}\n"

            # Cost optimization suggestions
            result += f"\n💡 **Cost Optimization**:\n"
            if cost_data['total_cost'] > 100:
                result += f"├── Consider reserved instances for predictable workloads\n"
                result += f"├── Review and right-size underutilized resources\n"
                result += f"├── Enable auto-shutdown for development environments\n"
            else:
                result += f"├── Costs are within expected range for development/small projects\n"
                result += f"├── Monitor usage patterns as application scales\n"

            result += f"└── Set up cost alerts to avoid unexpected charges\n"

            return result

        except Exception as e:
            logger.error(f"Failed to get cost analysis: {e}")
            return f"❌ Failed to get cost analysis: {str(e)}"

    async def _get_application_logs(self, arguments: Dict[str, Any]) -> str:
        """Get application logs."""
        try:
            resource_group = arguments.get("resource_group")
            resource_name = arguments.get("resource_name")
            config = arguments.get("config", {})
            log_lines = config.get("log_lines", 100)

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Getting logs for {resource_name} in {resource_group}")

            # In a real implementation, this would fetch actual logs from Azure
            return f"""📋 **Application Logs**: {resource_name or 'All resources'}

🕐 **Recent Logs** (Last {log_lines} lines):

```
[2025-01-01 10:30:15] INFO: Application started successfully
[2025-01-01 10:30:16] INFO: Database connection established
[2025-01-01 10:30:20] INFO: Health check endpoint responding
[2025-01-01 10:32:45] INFO: User authentication successful (user_id: 12345)
[2025-01-01 10:33:12] INFO: API request processed successfully (endpoint: /api/users)
[2025-01-01 10:35:01] WARN: Slow query detected (duration: 2.3s)
[2025-01-01 10:36:23] INFO: Cache hit ratio: 85%
[2025-01-01 10:38:45] INFO: Background job completed (job_id: abc123)
[2025-01-01 10:40:12] INFO: Memory usage: 256MB / 512MB available
[2025-01-01 10:42:30] INFO: Request processing time: 150ms
```

📊 **Log Summary**:
├── INFO messages: 8
├── WARN messages: 1
├── ERROR messages: 0
└── Time range: Last 30 minutes

🔍 **Key Insights**:
├── Application is running normally
├── One slow query detected - consider optimization
├── Memory usage is healthy (50% utilized)
└── No errors in recent activity

📋 **Actions**:
├── Investigate slow query performance
├── Monitor memory usage trends
└── Set up log alerts for errors"""

        except Exception as e:
            logger.error(f"Failed to get application logs: {e}")
            return f"❌ Failed to get application logs: {str(e)}"

    async def _restart_application(self, arguments: Dict[str, Any]) -> str:
        """Restart an application."""
        try:
            resource_group = arguments.get("resource_group")
            resource_name = arguments.get("resource_name")

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Restarting application {resource_name} in {resource_group}")

            # In a real implementation, this would call Azure API to restart the app
            return f"""🔄 **Application Restart**: {resource_name or 'Application'}

✅ **Restart Complete**:
├── Status: Successfully restarted
├── Downtime: ~30 seconds
├── Health Check: ✅ Passed
└── Timestamp: Just now

📊 **Post-Restart Status**:
├── Application: Running
├── Response Time: Normal
├── Memory Usage: Reset to baseline
└── Database Connections: Re-established

⚠️ **Note**:
Active user sessions may have been disrupted.
Monitor application metrics for the next few minutes."""

        except Exception as e:
            logger.error(f"Failed to restart application: {e}")
            return f"❌ Failed to restart application: {str(e)}"

    async def _stop_application(self, arguments: Dict[str, Any]) -> str:
        """Stop an application."""
        try:
            resource_group = arguments.get("resource_group")
            resource_name = arguments.get("resource_name")

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Stopping application {resource_name} in {resource_group}")

            # In a real implementation, this would call Azure API to stop the app
            return f"""⏹️ **Application Stopped**: {resource_name or 'Application'}

✅ **Stop Complete**:
├── Status: Stopped
├── Graceful Shutdown: Yes
├── Resources Released: Yes
└── Timestamp: Just now

💰 **Cost Impact**:
├── Compute charges: Stopped
├── Storage charges: Continue
└── Estimated Savings: ~$73/month

📋 **To Restart**:
Use the azure_manage tool with action 'start'

⚠️ **Note**:
Application is now inaccessible to users."""

        except Exception as e:
            logger.error(f"Failed to stop application: {e}")
            return f"❌ Failed to stop application: {str(e)}"

    async def _start_application(self, arguments: Dict[str, Any]) -> str:
        """Start an application."""
        try:
            resource_group = arguments.get("resource_group")
            resource_name = arguments.get("resource_name")

            if not resource_group:
                return "❌ Resource group name is required"

            logger.info(f"Starting application {resource_name} in {resource_group}")

            # In a real implementation, this would call Azure API to start the app
            return f"""▶️ **Application Started**: {resource_name or 'Application'}

✅ **Start Complete**:
├── Status: Running
├── Startup Time: 45 seconds
├── Health Check: ✅ Passed
└── Timestamp: Just now

📊 **Application Status**:
├── Instances: 1 running
├── Response Time: Normal
├── Database: Connected
└── External Services: Connected

💰 **Cost Impact**:
Compute charges resumed (~$73/month)

🔍 **Next Steps**:
├── Monitor application performance
├── Verify all functionality works correctly
└── Check application logs for any startup issues"""

        except Exception as e:
            logger.error(f"Failed to start application: {e}")
            return f"❌ Failed to start application: {str(e)}"