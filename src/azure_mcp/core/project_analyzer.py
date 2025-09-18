"""Project analysis engine for detecting project types and generating deployment configurations."""

import json
import logging
import os
import toml
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

logger = logging.getLogger(__name__)


class ProjectAnalyzer:
    """Analyzes project structure to determine deployment configuration."""

    def __init__(self):
        """Initialize the project analyzer."""
        self.project_types = {
            "react": {
                "patterns": ["package.json", "src/App.js", "src/App.jsx", "src/App.tsx"],
                "dependencies": ["react", "react-dom"],
                "service": "static_web_app",
                "runtime": "NODE|18-lts"
            },
            "vue": {
                "patterns": ["package.json", "src/App.vue"],
                "dependencies": ["vue"],
                "service": "static_web_app",
                "runtime": "NODE|18-lts"
            },
            "angular": {
                "patterns": ["package.json", "angular.json", "src/app/app.component.ts"],
                "dependencies": ["@angular/core"],
                "service": "static_web_app",
                "runtime": "NODE|18-lts"
            },
            "nextjs": {
                "patterns": ["package.json", "next.config.js", "pages", "app"],
                "dependencies": ["next", "react"],
                "service": "app_service",
                "runtime": "NODE|18-lts"
            },
            "nuxt": {
                "patterns": ["package.json", "nuxt.config.js", "nuxt.config.ts"],
                "dependencies": ["nuxt"],
                "service": "app_service",
                "runtime": "NODE|18-lts"
            },
            "nodejs": {
                "patterns": ["package.json", "server.js", "app.js", "index.js"],
                "dependencies": ["express", "fastify", "koa"],
                "service": "app_service",
                "runtime": "NODE|18-lts"
            },
            "python_django": {
                "patterns": ["manage.py", "requirements.txt", "pyproject.toml"],
                "dependencies": ["Django"],
                "service": "app_service",
                "runtime": "PYTHON|3.11"
            },
            "python_flask": {
                "patterns": ["app.py", "main.py", "requirements.txt"],
                "dependencies": ["Flask"],
                "service": "app_service",
                "runtime": "PYTHON|3.11"
            },
            "python_fastapi": {
                "patterns": ["main.py", "requirements.txt", "pyproject.toml"],
                "dependencies": ["fastapi", "uvicorn"],
                "service": "app_service",
                "runtime": "PYTHON|3.11"
            },
            "dotnet": {
                "patterns": ["*.csproj", "*.sln", "Program.cs"],
                "dependencies": [],
                "service": "app_service",
                "runtime": "DOTNETCORE|7.0"
            },
            "static": {
                "patterns": ["index.html", "*.html"],
                "dependencies": [],
                "service": "static_web_app",
                "runtime": "static"
            },
            "docker": {
                "patterns": ["Dockerfile", "docker-compose.yml"],
                "dependencies": [],
                "service": "container_instance",
                "runtime": "docker"
            }
        }

        self.environment_configs = {
            "dev": {
                "sku": "F1",  # Free tier
                "instances": 1,
                "database_tier": "Basic",
                "storage_tier": "Standard_LRS",
                "enable_monitoring": False,
                "enable_cdn": False,
                "enable_ssl": True
            },
            "staging": {
                "sku": "B1",  # Basic tier
                "instances": 1,
                "database_tier": "Standard",
                "storage_tier": "Standard_LRS",
                "enable_monitoring": True,
                "enable_cdn": False,
                "enable_ssl": True
            },
            "production": {
                "sku": "S1",  # Standard tier
                "instances": 2,
                "database_tier": "Standard",
                "storage_tier": "Standard_GRS",
                "enable_monitoring": True,
                "enable_cdn": True,
                "enable_ssl": True
            }
        }

    async def analyze_project(self, project_path: str) -> Dict[str, Any]:
        """Analyze a project and return deployment configuration."""
        try:
            logger.info(f"Analyzing project at {project_path}")

            project_path = Path(project_path).resolve()
            if not project_path.exists():
                raise ValueError(f"Project path does not exist: {project_path}")

            # Detect project type
            project_type = await self._detect_project_type(project_path)

            # Load project configuration if exists
            project_config = await self._load_project_config(project_path)

            # Generate deployment configuration
            deployment_config = await self._generate_deployment_config(
                project_type, project_config, project_path
            )

            result = {
                "project_path": str(project_path),
                "project_type": project_type,
                "project_config": project_config,
                "deployment_config": deployment_config,
                "analysis_timestamp": "2025-01-01T00:00:00Z"  # Would use datetime.utcnow()
            }

            logger.info(f"Project analysis complete. Type: {project_type}")
            return result

        except Exception as e:
            logger.error(f"Project analysis failed: {e}")
            raise

    async def _detect_project_type(self, project_path: Path) -> str:
        """Detect the project type based on files and dependencies."""
        scores = {}

        for project_type, config in self.project_types.items():
            score = 0

            # Check for file patterns
            for pattern in config["patterns"]:
                if self._check_pattern(project_path, pattern):
                    score += 10

            # Check dependencies
            dependencies = await self._get_dependencies(project_path)
            for dep in config["dependencies"]:
                if dep in dependencies:
                    score += 20

            if score > 0:
                scores[project_type] = score

        if not scores:
            return "static"  # Default fallback

        # Return the highest scoring type
        return max(scores, key=scores.get)

    def _check_pattern(self, project_path: Path, pattern: str) -> bool:
        """Check if a pattern exists in the project."""
        if "*" in pattern:
            # Glob pattern
            return len(list(project_path.rglob(pattern))) > 0
        else:
            # Direct file/directory check
            return (project_path / pattern).exists()

    async def _get_dependencies(self, project_path: Path) -> List[str]:
        """Get project dependencies from various package files."""
        dependencies = []

        # Node.js projects
        package_json = project_path / "package.json"
        if package_json.exists():
            try:
                with open(package_json) as f:
                    data = json.load(f)
                    deps = data.get("dependencies", {})
                    dev_deps = data.get("devDependencies", {})
                    dependencies.extend(list(deps.keys()) + list(dev_deps.keys()))
            except Exception as e:
                logger.warning(f"Failed to parse package.json: {e}")

        # Python projects
        requirements_txt = project_path / "requirements.txt"
        if requirements_txt.exists():
            try:
                with open(requirements_txt) as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            # Extract package name (before == or >=)
                            pkg_name = line.split("==")[0].split(">=")[0].split("<=")[0]
                            dependencies.append(pkg_name)
            except Exception as e:
                logger.warning(f"Failed to parse requirements.txt: {e}")

        # Python pyproject.toml
        pyproject_toml = project_path / "pyproject.toml"
        if pyproject_toml.exists():
            try:
                data = toml.load(pyproject_toml)
                deps = data.get("project", {}).get("dependencies", [])
                for dep in deps:
                    pkg_name = dep.split("==")[0].split(">=")[0].split("<=")[0]
                    dependencies.append(pkg_name)
            except Exception as e:
                logger.warning(f"Failed to parse pyproject.toml: {e}")

        return dependencies

    async def _load_project_config(self, project_path: Path) -> Dict[str, Any]:
        """Load project-specific configuration."""
        config_file = project_path / "azure-mcp.toml"
        if config_file.exists():
            try:
                return toml.load(config_file)
            except Exception as e:
                logger.warning(f"Failed to load azure-mcp.toml: {e}")

        return {}

    async def _generate_deployment_config(
        self,
        project_type: str,
        project_config: Dict[str, Any],
        project_path: Path
    ) -> Dict[str, Any]:
        """Generate deployment configuration based on project analysis."""

        type_config = self.project_types.get(project_type, self.project_types["static"])

        # Base configuration
        config = {
            "service_type": type_config["service"],
            "runtime_stack": type_config["runtime"],
            "build_config": await self._generate_build_config(project_type, project_path),
            "environment_configs": {}
        }

        # Generate environment-specific configurations
        for env_name, env_defaults in self.environment_configs.items():
            env_config = env_defaults.copy()

            # Override with project-specific settings
            if "environments" in project_config:
                env_overrides = project_config["environments"].get(env_name, {})
                env_config.update(env_overrides)

            config["environment_configs"][env_name] = env_config

        # Add database configuration if needed
        if await self._needs_database(project_type, project_config):
            config["database"] = await self._generate_database_config(project_config)

        # Add storage configuration if needed
        if await self._needs_storage(project_type, project_config):
            config["storage"] = await self._generate_storage_config(project_config)

        return config

    async def _generate_build_config(self, project_type: str, project_path: Path) -> Dict[str, Any]:
        """Generate build configuration based on project type."""

        if project_type in ["react", "vue", "angular"]:
            return {
                "build_command": "npm run build",
                "output_location": "build" if project_type == "react" else "dist",
                "app_location": "/",
                "api_location": None
            }
        elif project_type == "nextjs":
            return {
                "build_command": "npm run build",
                "start_command": "npm start",
                "install_command": "npm install",
                "app_location": "/"
            }
        elif project_type in ["python_django", "python_flask", "python_fastapi"]:
            return {
                "build_command": "pip install -r requirements.txt",
                "start_command": self._get_python_start_command(project_type, project_path),
                "app_location": "/"
            }
        elif project_type == "nodejs":
            return {
                "build_command": "npm install",
                "start_command": "npm start",
                "app_location": "/"
            }
        elif project_type == "docker":
            return {
                "dockerfile": "Dockerfile",
                "context": "."
            }
        else:
            return {
                "app_location": "/",
                "output_location": "/"
            }

    def _get_python_start_command(self, project_type: str, project_path: Path) -> str:
        """Determine the start command for Python projects."""
        if project_type == "python_django":
            return "python manage.py runserver 0.0.0.0:8000"
        elif project_type == "python_fastapi":
            # Check for main.py or app.py
            if (project_path / "main.py").exists():
                return "uvicorn main:app --host 0.0.0.0 --port 8000"
            elif (project_path / "app.py").exists():
                return "uvicorn app:app --host 0.0.0.0 --port 8000"
        elif project_type == "python_flask":
            if (project_path / "app.py").exists():
                return "python app.py"
            elif (project_path / "main.py").exists():
                return "python main.py"

        return "python app.py"  # Default

    async def _needs_database(self, project_type: str, project_config: Dict[str, Any]) -> bool:
        """Determine if the project needs a database."""
        # Check explicit configuration
        if "database" in project_config.get("project", {}):
            return project_config["project"]["database"] is not False

        # Check by project type
        return project_type in ["python_django", "dotnet"]

    async def _needs_storage(self, project_type: str, project_config: Dict[str, Any]) -> bool:
        """Determine if the project needs additional storage."""
        # Check explicit configuration
        if "storage" in project_config.get("project", {}):
            return project_config["project"]["storage"] is not False

        # Static sites always need storage
        return project_type in ["static", "react", "vue", "angular"]

    async def _generate_database_config(self, project_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate database configuration."""
        db_type = project_config.get("project", {}).get("database", "postgresql")

        return {
            "type": db_type,
            "name": "appdb",
            "collation": "SQL_Latin1_General_CP1_CI_AS" if db_type == "sqlserver" else None
        }

    async def _generate_storage_config(self, project_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate storage configuration."""
        return {
            "type": "blob",
            "public_access": True,
            "cors_enabled": True
        }

    def get_cost_estimate(
        self,
        deployment_config: Dict[str, Any],
        environment: str
    ) -> Dict[str, Any]:
        """Estimate monthly costs for a deployment configuration."""

        env_config = deployment_config["environment_configs"].get(environment, {})
        service_type = deployment_config["service_type"]

        # Cost estimates (simplified)
        costs = {}
        total = 0

        # App Service costs
        if service_type in ["app_service"]:
            sku = env_config.get("sku", "F1")
            sku_costs = {
                "F1": 0,      # Free
                "D1": 9.49,   # Shared
                "B1": 13.14,  # Basic
                "B2": 26.28,  # Basic
                "S1": 73.00,  # Standard
                "S2": 146.00, # Standard
                "P1": 219.00  # Premium
            }
            app_cost = sku_costs.get(sku, 73.00)
            costs["App Service"] = app_cost
            total += app_cost

        # Static Web App costs
        elif service_type == "static_web_app":
            costs["Static Web App"] = 0  # Free tier

        # Database costs
        if "database" in deployment_config:
            db_tier = env_config.get("database_tier", "Basic")
            db_costs = {
                "Basic": 25.00,
                "Standard": 75.00,
                "Premium": 250.00
            }
            db_cost = db_costs.get(db_tier, 25.00)
            costs["Database"] = db_cost
            total += db_cost

        # Storage costs
        if "storage" in deployment_config:
            storage_tier = env_config.get("storage_tier", "Standard_LRS")
            storage_costs = {
                "Standard_LRS": 5.00,
                "Standard_GRS": 10.00,
                "Premium_LRS": 25.00
            }
            storage_cost = storage_costs.get(storage_tier, 5.00)
            costs["Storage"] = storage_cost
            total += storage_cost

        # CDN costs
        if env_config.get("enable_cdn", False):
            costs["CDN"] = 15.00
            total += 15.00

        # Monitoring costs
        if env_config.get("enable_monitoring", False):
            costs["Application Insights"] = 5.00
            total += 5.00

        return {
            "environment": environment,
            "monthly_estimate": round(total, 2),
            "currency": "USD",
            "breakdown": costs,
            "note": "Estimates are approximate and may vary based on usage"
        }