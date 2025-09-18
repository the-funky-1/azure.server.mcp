"""Cost optimization intelligence for Azure deployments."""

import logging
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class CostOptimizer:
    """Provides intelligent cost optimization recommendations."""

    def __init__(self):
        """Initialize the cost optimizer."""
        # Cost data based on Azure pricing (simplified for demo)
        self.service_costs = {
            "app_service": {
                "F1": {"monthly": 0, "tier": "Free", "compute_hours": 60*24},  # 60 days free
                "D1": {"monthly": 9.49, "tier": "Shared", "compute_hours": None},
                "B1": {"monthly": 13.14, "tier": "Basic", "compute_hours": None},
                "B2": {"monthly": 26.28, "tier": "Basic", "compute_hours": None},
                "S1": {"monthly": 73.00, "tier": "Standard", "compute_hours": None},
                "S2": {"monthly": 146.00, "tier": "Standard", "compute_hours": None},
                "P1": {"monthly": 219.00, "tier": "Premium", "compute_hours": None},
            },
            "sql_database": {
                "Basic": {"monthly": 4.99, "dtu": 5, "storage_gb": 2},
                "S0": {"monthly": 15.00, "dtu": 10, "storage_gb": 250},
                "S1": {"monthly": 30.00, "dtu": 20, "storage_gb": 250},
                "S2": {"monthly": 75.00, "dtu": 50, "storage_gb": 250},
                "P1": {"monthly": 465.00, "dtu": 125, "storage_gb": 500},
            },
            "storage": {
                "Standard_LRS": {"monthly_per_gb": 0.02, "transactions_per_10k": 0.04},
                "Standard_GRS": {"monthly_per_gb": 0.04, "transactions_per_10k": 0.04},
                "Premium_LRS": {"monthly_per_gb": 0.15, "transactions_per_10k": 0.065},
            },
            "static_web_app": {
                "Free": {"monthly": 0, "bandwidth_gb": 100, "custom_domains": 2},
                "Standard": {"monthly": 9.00, "bandwidth_gb": 250, "custom_domains": 5},
            }
        }

        self.environment_recommendations = {
            "dev": {
                "auto_shutdown": True,
                "lower_tier_ok": True,
                "shared_resources_ok": True,
                "monitoring_level": "basic"
            },
            "staging": {
                "auto_shutdown": False,
                "lower_tier_ok": False,
                "shared_resources_ok": False,
                "monitoring_level": "standard"
            },
            "production": {
                "auto_shutdown": False,
                "lower_tier_ok": False,
                "shared_resources_ok": False,
                "monitoring_level": "premium"
            }
        }

    def analyze_deployment_costs(
        self,
        deployment_config: Dict[str, Any],
        environment: str
    ) -> Dict[str, Any]:
        """Analyze deployment costs and provide optimization recommendations."""

        env_config = deployment_config["environment_configs"].get(environment, {})
        service_type = deployment_config["service_type"]

        # Calculate base costs
        base_cost_breakdown = self._calculate_base_costs(deployment_config, environment)
        base_monthly_cost = sum(base_cost_breakdown.values())

        # Generate optimization recommendations
        optimizations = self._generate_optimizations(deployment_config, environment)

        # Calculate optimized costs
        optimized_cost_breakdown = self._apply_optimizations(
            base_cost_breakdown, optimizations
        )
        optimized_monthly_cost = sum(optimized_cost_breakdown.values())

        # Generate recommendations summary
        recommendations = self._format_recommendations(optimizations)

        return {
            "environment": environment,
            "service_type": service_type,
            "base_cost": {
                "monthly_total": round(base_monthly_cost, 2),
                "breakdown": {k: round(v, 2) for k, v in base_cost_breakdown.items()}
            },
            "optimized_cost": {
                "monthly_total": round(optimized_monthly_cost, 2),
                "breakdown": {k: round(v, 2) for k, v in optimized_cost_breakdown.items()},
                "savings": round(base_monthly_cost - optimized_monthly_cost, 2),
                "savings_percentage": round(
                    ((base_monthly_cost - optimized_monthly_cost) / base_monthly_cost * 100)
                    if base_monthly_cost > 0 else 0, 1
                )
            },
            "recommendations": recommendations,
            "cost_alerts": self._generate_cost_alerts(base_monthly_cost, environment),
            "analysis_timestamp": datetime.utcnow().isoformat()
        }

    def _calculate_base_costs(
        self,
        deployment_config: Dict[str, Any],
        environment: str
    ) -> Dict[str, float]:
        """Calculate base costs for the deployment."""

        costs = {}
        env_config = deployment_config["environment_configs"].get(environment, {})
        service_type = deployment_config["service_type"]

        # App Service costs
        if service_type in ["app_service"]:
            sku = env_config.get("sku", "F1")
            instances = env_config.get("instances", 1)

            if sku in self.service_costs["app_service"]:
                base_cost = self.service_costs["app_service"][sku]["monthly"]
                costs["App Service"] = base_cost * instances
            else:
                costs["App Service"] = 73.00 * instances  # Default to S1

        # Static Web App costs
        elif service_type == "static_web_app":
            tier = env_config.get("tier", "Free")
            costs["Static Web App"] = self.service_costs["static_web_app"].get(
                tier, {"monthly": 0}
            )["monthly"]

        # Database costs
        if "database" in deployment_config:
            db_tier = env_config.get("database_tier", "Basic")
            if db_tier in self.service_costs["sql_database"]:
                costs["SQL Database"] = self.service_costs["sql_database"][db_tier]["monthly"]
            else:
                costs["SQL Database"] = 4.99  # Default to Basic

        # Storage costs (estimated 10GB usage for dev, 100GB for prod)
        if "storage" in deployment_config or service_type == "static_web_app":
            storage_tier = env_config.get("storage_tier", "Standard_LRS")
            estimated_gb = 10 if environment == "dev" else (50 if environment == "staging" else 100)

            if storage_tier in self.service_costs["storage"]:
                monthly_per_gb = self.service_costs["storage"][storage_tier]["monthly_per_gb"]
                costs["Storage"] = estimated_gb * monthly_per_gb
            else:
                costs["Storage"] = estimated_gb * 0.02  # Default to Standard_LRS

        # Additional services
        if env_config.get("enable_cdn", False):
            costs["CDN"] = 8.50  # Azure CDN Standard

        if env_config.get("enable_monitoring", False):
            costs["Application Insights"] = 2.30  # Basic monitoring

        return costs

    def _generate_optimizations(
        self,
        deployment_config: Dict[str, Any],
        environment: str
    ) -> List[Dict[str, Any]]:
        """Generate cost optimization recommendations."""

        optimizations = []
        env_config = deployment_config["environment_configs"].get(environment, {})
        env_defaults = self.environment_recommendations.get(environment, {})

        # App Service optimizations
        if deployment_config["service_type"] == "app_service":
            current_sku = env_config.get("sku", "F1")
            instances = env_config.get("instances", 1)

            # Suggest lower SKU for dev environments
            if environment == "dev" and current_sku != "F1":
                optimizations.append({
                    "type": "sku_downgrade",
                    "service": "App Service",
                    "current": current_sku,
                    "recommended": "F1",
                    "reason": "Free tier sufficient for development",
                    "monthly_savings": self.service_costs["app_service"][current_sku]["monthly"] * instances
                })

            # Auto-shutdown for dev environments
            if environment == "dev" and env_defaults.get("auto_shutdown"):
                # Assume 60% usage time for dev (workdays only)
                usage_factor = 0.4  # 40% uptime savings
                current_cost = self.service_costs["app_service"].get(
                    current_sku, {"monthly": 73.00}
                )["monthly"]
                optimizations.append({
                    "type": "auto_shutdown",
                    "service": "App Service",
                    "reason": "Auto-shutdown during off-hours",
                    "monthly_savings": current_cost * instances * usage_factor
                })

        # Database optimizations
        if "database" in deployment_config:
            current_tier = env_config.get("database_tier", "Basic")

            # Suggest Basic tier for dev
            if environment == "dev" and current_tier != "Basic":
                current_cost = self.service_costs["sql_database"].get(
                    current_tier, {"monthly": 30.00}
                )["monthly"]
                basic_cost = self.service_costs["sql_database"]["Basic"]["monthly"]

                optimizations.append({
                    "type": "database_downgrade",
                    "service": "SQL Database",
                    "current": current_tier,
                    "recommended": "Basic",
                    "reason": "Basic tier sufficient for development workloads",
                    "monthly_savings": current_cost - basic_cost
                })

        # Storage optimizations
        storage_tier = env_config.get("storage_tier", "Standard_LRS")
        if storage_tier == "Standard_GRS" and environment in ["dev", "staging"]:
            optimizations.append({
                "type": "storage_downgrade",
                "service": "Storage",
                "current": storage_tier,
                "recommended": "Standard_LRS",
                "reason": "Local redundancy sufficient for non-production",
                "monthly_savings": 10.00  # Estimated savings
            })

        # Reserved instances for production
        if environment == "production" and deployment_config["service_type"] == "app_service":
            current_sku = env_config.get("sku", "S1")
            if current_sku in ["S1", "S2", "P1", "P2"]:
                current_cost = self.service_costs["app_service"].get(
                    current_sku, {"monthly": 73.00}
                )["monthly"]
                reserved_savings = current_cost * 0.37  # 37% savings typical

                optimizations.append({
                    "type": "reserved_instance",
                    "service": "App Service",
                    "current": "Pay-as-you-go",
                    "recommended": "1-year Reserved Instance",
                    "reason": "Long-term commitment saves 37%",
                    "monthly_savings": reserved_savings
                })

        return optimizations

    def _apply_optimizations(
        self,
        base_costs: Dict[str, float],
        optimizations: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """Apply optimizations to calculate optimized costs."""

        optimized_costs = base_costs.copy()

        for opt in optimizations:
            service = opt["service"]
            savings = opt.get("monthly_savings", 0)

            if service in optimized_costs:
                optimized_costs[service] = max(0, optimized_costs[service] - savings)

        return optimized_costs

    def _format_recommendations(self, optimizations: List[Dict[str, Any]]) -> List[str]:
        """Format optimization recommendations for display."""

        recommendations = []

        for opt in optimizations:
            opt_type = opt["type"]
            service = opt["service"]
            savings = opt.get("monthly_savings", 0)

            if opt_type == "sku_downgrade":
                recommendations.append(
                    f"💡 **{service}**: Use {opt['recommended']} instead of {opt['current']} "
                    f"(saves ${savings:.2f}/month) - {opt['reason']}"
                )
            elif opt_type == "auto_shutdown":
                recommendations.append(
                    f"⏰ **{service}**: Enable auto-shutdown during off-hours "
                    f"(saves ${savings:.2f}/month) - {opt['reason']}"
                )
            elif opt_type == "database_downgrade":
                recommendations.append(
                    f"🗄️ **{service}**: Use {opt['recommended']} tier instead of {opt['current']} "
                    f"(saves ${savings:.2f}/month) - {opt['reason']}"
                )
            elif opt_type == "storage_downgrade":
                recommendations.append(
                    f"💾 **{service}**: Use {opt['recommended']} instead of {opt['current']} "
                    f"(saves ${savings:.2f}/month) - {opt['reason']}"
                )
            elif opt_type == "reserved_instance":
                recommendations.append(
                    f"🔒 **{service}**: Purchase {opt['recommended']} "
                    f"(saves ${savings:.2f}/month) - {opt['reason']}"
                )

        if not recommendations:
            recommendations.append("✅ **Already optimized**: No cost optimizations identified")

        return recommendations

    def _generate_cost_alerts(self, monthly_cost: float, environment: str) -> List[str]:
        """Generate cost alerts and warnings."""

        alerts = []

        # Environment-specific cost thresholds
        thresholds = {
            "dev": {"warning": 50, "critical": 100},
            "staging": {"warning": 150, "critical": 300},
            "production": {"warning": 500, "critical": 1000}
        }

        env_thresholds = thresholds.get(environment, thresholds["production"])

        if monthly_cost > env_thresholds["critical"]:
            alerts.append(
                f"🚨 **Critical**: Monthly cost ${monthly_cost:.2f} exceeds "
                f"${env_thresholds['critical']} threshold for {environment}"
            )
        elif monthly_cost > env_thresholds["warning"]:
            alerts.append(
                f"⚠️ **Warning**: Monthly cost ${monthly_cost:.2f} exceeds "
                f"${env_thresholds['warning']} threshold for {environment}"
            )

        # Dev environment specific alerts
        if environment == "dev" and monthly_cost > 25:
            alerts.append(
                "💡 **Tip**: Consider using Azure Dev/Test pricing or student credits for development"
            )

        return alerts

    def get_cost_comparison(
        self,
        deployment_configs: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Compare costs across multiple environments."""

        comparison = {}
        total_monthly = 0

        for env, config in deployment_configs.items():
            analysis = self.analyze_deployment_costs(config, env)
            comparison[env] = {
                "base_cost": analysis["base_cost"]["monthly_total"],
                "optimized_cost": analysis["optimized_cost"]["monthly_total"],
                "savings": analysis["optimized_cost"]["savings"]
            }
            total_monthly += analysis["optimized_cost"]["monthly_total"]

        return {
            "environments": comparison,
            "total_monthly_optimized": round(total_monthly, 2),
            "total_annual_optimized": round(total_monthly * 12, 2),
            "recommendations": [
                "🔄 **Regular Review**: Review costs monthly to identify optimization opportunities",
                "📊 **Cost Monitoring**: Set up Azure Cost Management alerts",
                "🏷️ **Resource Tagging**: Tag all resources for better cost tracking"
            ]
        }