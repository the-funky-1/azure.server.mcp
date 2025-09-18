"""Azure resource naming utilities."""

import re
from typing import Dict


def generate_resource_names(base_name: str, environment: str) -> Dict[str, str]:
    """Generate consistent Azure resource names following naming conventions."""

    # Sanitize base name (remove special characters, limit length)
    clean_base = re.sub(r'[^a-zA-Z0-9]', '', base_name.lower())[:15]
    clean_env = environment.lower()

    # Azure resource naming patterns
    names = {
        "base_name": clean_base,
        "environment": clean_env,
        "resource_group": f"{clean_base}-{clean_env}",
        "app_service_plan": f"{clean_base}-{clean_env}-asp",
        "web_app": f"{clean_base}-{clean_env}-app",
        "static_web_app": f"{clean_base}-{clean_env}-swa",
        "storage_account": f"{clean_base}{clean_env}storage"[:24],  # Storage accounts have 24 char limit
        "sql_server": f"{clean_base}-{clean_env}-sql",
        "sql_database": "appdb",
        "key_vault": f"{clean_base}-{clean_env}-kv",
        "container_group": f"{clean_base}-{clean_env}-cg",
        "app_insights": f"{clean_base}-{clean_env}-ai"
    }

    return names


def validate_azure_name(name: str, resource_type: str) -> bool:
    """Validate Azure resource name against naming rules."""

    validation_rules = {
        "resource_group": {
            "max_length": 90,
            "min_length": 1,
            "pattern": r"^[a-zA-Z0-9._\-()]+$",
            "description": "Alphanumerics, underscores, parentheses, hyphens, periods"
        },
        "storage_account": {
            "max_length": 24,
            "min_length": 3,
            "pattern": r"^[a-z0-9]+$",
            "description": "Lowercase letters and numbers only"
        },
        "web_app": {
            "max_length": 60,
            "min_length": 2,
            "pattern": r"^[a-zA-Z0-9\-]+$",
            "description": "Alphanumerics and hyphens"
        },
        "sql_server": {
            "max_length": 63,
            "min_length": 1,
            "pattern": r"^[a-z0-9\-]+$",
            "description": "Lowercase alphanumerics and hyphens"
        }
    }

    if resource_type not in validation_rules:
        return True  # No specific rules, assume valid

    rules = validation_rules[resource_type]

    # Check length
    if len(name) < rules["min_length"] or len(name) > rules["max_length"]:
        return False

    # Check pattern
    if not re.match(rules["pattern"], name):
        return False

    return True


def suggest_alternative_name(name: str, resource_type: str) -> str:
    """Suggest an alternative valid name if the current one is invalid."""

    if validate_azure_name(name, resource_type):
        return name

    # Clean up the name based on resource type requirements
    if resource_type == "storage_account":
        # Lowercase, remove special chars, limit length
        clean_name = re.sub(r'[^a-z0-9]', '', name.lower())[:24]
        if len(clean_name) < 3:
            clean_name = f"{clean_name}storage"[:24]
        return clean_name

    elif resource_type == "sql_server":
        # Lowercase, allow hyphens, limit length
        clean_name = re.sub(r'[^a-z0-9\-]', '', name.lower())[:63]
        if len(clean_name) < 1:
            clean_name = "sqlserver"
        return clean_name

    elif resource_type == "web_app":
        # Allow alphanumerics and hyphens, limit length
        clean_name = re.sub(r'[^a-zA-Z0-9\-]', '', name)[:60]
        if len(clean_name) < 2:
            clean_name = "webapp"
        return clean_name

    else:
        # Generic cleanup for resource groups and others
        clean_name = re.sub(r'[^a-zA-Z0-9._\-()]', '', name)[:90]
        if len(clean_name) < 1:
            clean_name = "resource"
        return clean_name