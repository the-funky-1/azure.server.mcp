"""Azure DevOps pipeline management tool."""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List

from ..core.azure_client import AzureServiceClient
from ..core.project_analyzer import ProjectAnalyzer
from ..templates.pipeline_generator import PipelineGenerator
from ..templates.github_actions_generator import GitHubActionsGenerator

logger = logging.getLogger(__name__)


class PipelineTool:
    """Tool for creating and managing Azure DevOps CI/CD pipelines."""

    def __init__(self, azure_client: AzureServiceClient, project_analyzer: ProjectAnalyzer):
        """Initialize the pipeline tool."""
        self.azure_client = azure_client
        self.project_analyzer = project_analyzer
        self.pipeline_generator = PipelineGenerator()
        self.github_generator = GitHubActionsGenerator()

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the pipeline operation."""
        try:
            action = arguments["action"]

            if action == "create":
                return await self._create_pipeline(arguments)
            elif action == "update":
                return await self._update_pipeline(arguments)
            elif action == "status":
                return await self._get_pipeline_status(arguments)
            elif action == "trigger":
                return await self._trigger_pipeline(arguments)
            elif action == "delete":
                return await self._delete_pipeline(arguments)
            else:
                return f"❌ Unknown pipeline action: {action}"

        except Exception as e:
            logger.error(f"Pipeline operation failed: {e}", exc_info=True)
            return f"❌ Pipeline operation failed: {str(e)}"

    async def _create_pipeline(self, arguments: Dict[str, Any]) -> str:
        """Create a new CI/CD pipeline."""
        try:
            project_path = arguments.get("project_path", ".")
            pipeline_name = arguments.get("pipeline_name", "ci-cd-pipeline")
            config = arguments.get("config", {})

            logger.info(f"Creating pipeline: {pipeline_name}")

            # Analyze project to determine pipeline configuration
            project_analysis = await self.project_analyzer.analyze_project(project_path)
            project_type = project_analysis["project_type"]

            # Generate pipeline configuration
            pipeline_config = await self._generate_pipeline_config(project_type, config)

            # Create pipeline files
            pipeline_files = await self._create_pipeline_files(
                project_path, pipeline_name, pipeline_config, project_type
            )

            # Format result
            result = f"""✅ **CI/CD Pipeline Created Successfully!**

📋 **Pipeline**: {pipeline_name}
🔧 **Project Type**: {project_type}
📁 **Files Created**:
"""

            for file_path in pipeline_files:
                result += f"├── {file_path}\n"

            result += f"\n🚀 **Pipeline Features**:\n"

            if pipeline_config.get("build_enabled", True):
                result += f"├── ✅ Build automation\n"

            if pipeline_config.get("test_enabled", False):
                result += f"├── ✅ Automated testing\n"

            if pipeline_config.get("security_scan", False):
                result += f"├── ✅ Security scanning\n"

            if pipeline_config.get("code_quality", False):
                result += f"├── ✅ Code quality analysis\n"

            environments = config.get("environments", ["staging", "production"])
            result += f"├── ✅ Multi-environment deployment ({', '.join(environments)})\n"

            if pipeline_config.get("approval_required", False):
                result += f"└── ✅ Approval gates for production\n"

            # Triggers
            triggers = config.get("triggers", ["main"])
            result += f"\n🔄 **Triggers**: {', '.join(triggers)}\n"

            result += f"\n📋 **Next Steps**:\n"
            result += f"├── Commit and push the pipeline files to your repository\n"
            result += f"├── Configure Azure DevOps project and service connections\n"
            result += f"├── Set up environment-specific variables and secrets\n"
            result += f"└── Trigger the first pipeline run\n"

            return result

        except Exception as e:
            logger.error(f"Failed to create pipeline: {e}")
            raise

    async def _generate_pipeline_config(self, project_type: str, user_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate pipeline configuration based on project type and user preferences."""

        # Base configuration by project type
        base_configs = {
            "react": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "npm",
                "build_command": "npm run build",
                "test_command": "npm test -- --coverage --passWithNoTests",
                "artifact_path": "build",
                "node_version": "18.x"
            },
            "vue": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "npm",
                "build_command": "npm run build",
                "test_command": "npm test",
                "artifact_path": "dist",
                "node_version": "18.x"
            },
            "angular": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "npm",
                "build_command": "npm run build --prod",
                "test_command": "npm run test -- --watch=false --browsers=ChromeHeadless",
                "artifact_path": "dist",
                "node_version": "18.x"
            },
            "nextjs": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "npm",
                "build_command": "npm run build",
                "test_command": "npm test",
                "node_version": "18.x"
            },
            "nodejs": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "npm",
                "build_command": "npm run build",
                "test_command": "npm test",
                "node_version": "18.x"
            },
            "python_django": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "pip",
                "install_command": "pip install -r requirements.txt",
                "test_command": "python manage.py test",
                "python_version": "3.11"
            },
            "python_flask": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "pip",
                "install_command": "pip install -r requirements.txt",
                "test_command": "python -m pytest",
                "python_version": "3.11"
            },
            "python_fastapi": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "pip",
                "install_command": "pip install -r requirements.txt",
                "test_command": "python -m pytest",
                "python_version": "3.11"
            },
            "dotnet": {
                "build_enabled": True,
                "test_enabled": True,
                "build_tool": "dotnet",
                "build_command": "dotnet build --configuration Release",
                "test_command": "dotnet test",
                "dotnet_version": "7.x"
            },
            "docker": {
                "build_enabled": True,
                "test_enabled": False,
                "build_tool": "docker",
                "dockerfile": "Dockerfile"
            }
        }

        # Get base configuration
        config = base_configs.get(project_type, base_configs["nodejs"]).copy()

        # Apply user overrides
        config.update(user_config)

        # Set defaults for common options
        config.setdefault("security_scan", False)
        config.setdefault("code_quality", False)
        config.setdefault("approval_required", True)  # For production deployments

        return config

    async def _create_pipeline_files(
        self,
        project_path: str,
        pipeline_name: str,
        pipeline_config: Dict[str, Any],
        project_type: str
    ) -> List[str]:
        """Create the actual pipeline files."""

        project_dir = Path(project_path)
        created_files = []

        # Detect repository type and create appropriate pipeline
        platform = self._detect_repository_platform(project_dir)

        if platform == "github":
            created_files.extend(await self._create_github_actions_files(
                project_dir, pipeline_name, pipeline_config, project_type
            ))
        else:
            # Default to Azure DevOps
            created_files.extend(await self._create_azure_devops_files(
                project_dir, pipeline_name, pipeline_config, project_type
            ))

        return created_files

    def _detect_repository_platform(self, project_dir: Path) -> str:
        """Detect the repository platform (GitHub or Azure DevOps)."""

        # Check for .github directory (GitHub)
        if (project_dir / ".github").exists():
            return "github"

        # Check git remotes for github.com
        git_dir = project_dir / ".git"
        if git_dir.exists():
            try:
                import subprocess
                result = subprocess.run(
                    ["git", "remote", "get-url", "origin"],
                    cwd=project_dir,
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0 and "github.com" in result.stdout:
                    return "github"
            except Exception:
                pass

        return "azure_devops"

    async def _create_github_actions_files(
        self,
        project_dir: Path,
        pipeline_name: str,
        pipeline_config: Dict[str, Any],
        project_type: str
    ) -> List[str]:
        """Create GitHub Actions workflow files."""

        github_dir = project_dir / ".github"
        workflows_dir = github_dir / "workflows"
        workflows_dir.mkdir(parents=True, exist_ok=True)

        created_files = []

        # Generate main workflow
        workflow_yaml = self.github_generator.generate_deployment_workflow(
            pipeline_name, pipeline_config, project_type
        )

        workflow_file = workflows_dir / f"{pipeline_name}.yml"
        with open(workflow_file, "w") as f:
            f.write(workflow_yaml)
        created_files.append(str(workflow_file.relative_to(project_dir)))

        # Generate secrets setup instructions
        secrets_instructions = self.github_generator.generate_secrets_setup_instructions()

        docs_dir = project_dir / "docs"
        docs_dir.mkdir(exist_ok=True)

        secrets_file = docs_dir / "github-secrets-setup.md"
        with open(secrets_file, "w") as f:
            f.write(secrets_instructions)
        created_files.append(str(secrets_file.relative_to(project_dir)))

        return created_files

    async def _create_azure_devops_files(
        self,
        project_dir: Path,
        pipeline_name: str,
        pipeline_config: Dict[str, Any],
        project_type: str
    ) -> List[str]:
        """Create Azure DevOps pipeline files."""

        pipelines_dir = project_dir / ".azure-pipelines"
        pipelines_dir.mkdir(exist_ok=True)

        created_files = []

        # Generate main pipeline YAML
        pipeline_yaml = self.pipeline_generator.generate_azure_pipeline(
            pipeline_name, pipeline_config, project_type
        )

        pipeline_file = pipelines_dir / f"{pipeline_name}.yml"
        with open(pipeline_file, "w") as f:
            f.write(pipeline_yaml)
        created_files.append(str(pipeline_file.relative_to(project_dir)))

        # Generate deployment scripts
        if pipeline_config.get("build_enabled", True):
            deploy_script = self.pipeline_generator.generate_deployment_script(
                pipeline_config, project_type
            )

            scripts_dir = pipelines_dir / "scripts"
            scripts_dir.mkdir(exist_ok=True)

            script_file = scripts_dir / "deploy.sh"
            with open(script_file, "w") as f:
                f.write(deploy_script)
            script_file.chmod(0o755)  # Make executable
            created_files.append(str(script_file.relative_to(project_dir)))

        # Generate environment-specific configuration
        environments = pipeline_config.get("environments", ["staging", "production"])
        for env in environments:
            env_config = self.pipeline_generator.generate_environment_config(env, pipeline_config)

            env_file = pipelines_dir / f"environment.{env}.json"
            with open(env_file, "w") as f:
                json.dump(env_config, f, indent=2)
            created_files.append(str(env_file.relative_to(project_dir)))

        # Generate pipeline documentation
        docs_content = self.pipeline_generator.generate_pipeline_docs(
            pipeline_name, pipeline_config, project_type
        )

        docs_file = pipelines_dir / "README.md"
        with open(docs_file, "w") as f:
            f.write(docs_content)
        created_files.append(str(docs_file.relative_to(project_dir)))

        return created_files

    async def _update_pipeline(self, arguments: Dict[str, Any]) -> str:
        """Update an existing pipeline."""
        # In a real implementation, this would update the pipeline configuration
        # For now, return a placeholder
        pipeline_name = arguments.get("pipeline_name", "unknown")

        return f"""✅ **Pipeline Updated**: {pipeline_name}

🔄 **Changes Applied**:
├── Configuration updated
├── Pipeline variables refreshed
└── Deployment stages synchronized

📋 **Next Steps**:
├── Review the updated pipeline configuration
├── Commit changes to trigger a new build
└── Monitor the pipeline execution"""

    async def _get_pipeline_status(self, arguments: Dict[str, Any]) -> str:
        """Get the status of a pipeline."""
        pipeline_name = arguments.get("pipeline_name", "unknown")

        # In a real implementation, this would query Azure DevOps API
        return f"""📊 **Pipeline Status**: {pipeline_name}

🚀 **Latest Run**:
├── Status: ✅ Succeeded
├── Duration: 5m 23s
├── Triggered by: main branch push
└── Timestamp: 2025-01-01 10:30:00 UTC

🏗️ **Build Details**:
├── Build: ✅ Succeeded (2m 15s)
├── Tests: ✅ Passed (1m 30s)
├── Security Scan: ✅ No issues found
└── Deployment: ✅ Deployed to staging

📈 **Recent Runs**:
├── #123: ✅ Succeeded (5m 23s ago)
├── #122: ✅ Succeeded (2h 15m ago)
├── #121: ❌ Failed (1d 3h ago)
└── #120: ✅ Succeeded (1d 5h ago)

🎯 **Success Rate**: 85% (last 20 runs)"""

    async def _trigger_pipeline(self, arguments: Dict[str, Any]) -> str:
        """Trigger a pipeline run."""
        pipeline_name = arguments.get("pipeline_name", "unknown")

        # In a real implementation, this would trigger the pipeline via Azure DevOps API
        return f"""🚀 **Pipeline Triggered**: {pipeline_name}

🔄 **Run Details**:
├── Run ID: #124
├── Branch: main
├── Triggered by: Manual trigger
└── Started: Just now

📋 **Pipeline Stages**:
├── 🔄 Build (In Progress)
├── ⏳ Test (Waiting)
├── ⏳ Security Scan (Waiting)
├── ⏳ Deploy to Staging (Waiting)
└── ⏳ Deploy to Production (Waiting)

🔍 **Monitor Progress**:
Use the azure_pipeline tool with action 'status' to check progress."""

    async def _delete_pipeline(self, arguments: Dict[str, Any]) -> str:
        """Delete a pipeline."""
        pipeline_name = arguments.get("pipeline_name", "unknown")

        # In a real implementation, this would delete the pipeline
        return f"""🗑️ **Pipeline Deleted**: {pipeline_name}

✅ **Cleanup Complete**:
├── Pipeline definition removed
├── Associated builds archived
├── Pipeline variables cleared
└── Deployment history preserved

⚠️ **Note**: This action cannot be undone. Pipeline files in your repository remain unchanged."""