"""Unit tests for project analyzer."""

import json
import pytest
from pathlib import Path
from unittest.mock import patch, mock_open

from azure_mcp.core.project_analyzer import ProjectAnalyzer


class TestProjectAnalyzer:
    """Test suite for ProjectAnalyzer."""

    @pytest.fixture
    def analyzer(self):
        """Create a ProjectAnalyzer instance."""
        return ProjectAnalyzer()

    @pytest.mark.asyncio
    async def test_detect_react_project(self, analyzer, tmp_path):
        """Test detection of React projects."""
        # Create React project structure
        package_json = {
            "name": "test-react-app",
            "dependencies": {
                "react": "^18.2.0",
                "react-dom": "^18.2.0"
            }
        }

        (tmp_path / "package.json").write_text(json.dumps(package_json))
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "App.js").write_text("export default function App() { return <div>Hello</div>; }")
        (tmp_path / "public").mkdir()
        (tmp_path / "public" / "index.html").write_text("<html><body><div id='root'></div></body></html>")

        # Analyze project
        analysis = await analyzer.analyze_project(str(tmp_path))

        # Assertions
        assert analysis["project_type"] == "react"
        assert analysis["deployment_config"]["service_type"] == "static_web_app"
        assert analysis["deployment_config"]["runtime_stack"] == "NODE|18-lts"

    @pytest.mark.asyncio
    async def test_detect_nodejs_api(self, analyzer, tmp_path):
        """Test detection of Node.js API projects."""
        # Create Node.js API project structure
        package_json = {
            "name": "test-api",
            "dependencies": {
                "express": "^4.18.0"
            },
            "scripts": {
                "start": "node server.js"
            }
        }

        (tmp_path / "package.json").write_text(json.dumps(package_json))
        (tmp_path / "server.js").write_text("const express = require('express'); const app = express();")

        # Analyze project
        analysis = await analyzer.analyze_project(str(tmp_path))

        # Assertions
        assert analysis["project_type"] == "nodejs"
        assert analysis["deployment_config"]["service_type"] == "app_service"
        assert analysis["deployment_config"]["runtime_stack"] == "NODE|18-lts"

    @pytest.mark.asyncio
    async def test_detect_python_django(self, analyzer, tmp_path):
        """Test detection of Django projects."""
        # Create Django project structure
        (tmp_path / "manage.py").write_text("#!/usr/bin/env python\nimport django\n")
        (tmp_path / "requirements.txt").write_text("Django>=4.2.0\npsycopg2>=2.9.0\n")

        # Analyze project
        analysis = await analyzer.analyze_project(str(tmp_path))

        # Assertions
        assert analysis["project_type"] == "python_django"
        assert analysis["deployment_config"]["service_type"] == "app_service"
        assert analysis["deployment_config"]["runtime_stack"] == "PYTHON|3.11"

    @pytest.mark.asyncio
    async def test_detect_static_site(self, analyzer, tmp_path):
        """Test detection of static websites."""
        # Create static site structure
        (tmp_path / "index.html").write_text("<html><head><title>Test</title></head><body><h1>Hello World</h1></body></html>")
        (tmp_path / "style.css").write_text("body { font-family: Arial; }")

        # Analyze project
        analysis = await analyzer.analyze_project(str(tmp_path))

        # Assertions
        assert analysis["project_type"] == "static"
        assert analysis["deployment_config"]["service_type"] == "static_web_app"

    @pytest.mark.asyncio
    async def test_docker_project(self, analyzer, tmp_path):
        """Test detection of Docker projects."""
        # Create Docker project structure
        dockerfile_content = """FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
"""
        (tmp_path / "Dockerfile").write_text(dockerfile_content)
        (tmp_path / "package.json").write_text('{"name": "docker-app"}')

        # Analyze project
        analysis = await analyzer.analyze_project(str(tmp_path))

        # Assertions
        assert analysis["project_type"] == "docker"
        assert analysis["deployment_config"]["service_type"] == "container_instance"

    @pytest.mark.asyncio
    async def test_project_config_override(self, analyzer, tmp_path):
        """Test project configuration overrides."""
        # Create project with custom config
        package_json = {"name": "test-app", "dependencies": {"react": "^18.0.0"}}
        config_content = """
[project]
name = "custom-app"
type = "react"

[environments.production]
region = "westus2"
sku = "Premium"
enable_cdn = true
"""

        (tmp_path / "package.json").write_text(json.dumps(package_json))
        (tmp_path / "src" / "App.js").touch()
        (tmp_path / "azure-mcp.toml").write_text(config_content)

        # Mock toml.load to return our config
        with patch("toml.load") as mock_toml:
            mock_toml.return_value = {
                "project": {"name": "custom-app", "type": "react"},
                "environments": {
                    "production": {
                        "region": "westus2",
                        "sku": "Premium",
                        "enable_cdn": True
                    }
                }
            }

            # Analyze project
            analysis = await analyzer.analyze_project(str(tmp_path))

            # Assertions
            prod_config = analysis["deployment_config"]["environment_configs"]["production"]
            assert prod_config["sku"] == "Premium"
            assert prod_config["enable_cdn"] is True

    def test_get_cost_estimate(self, analyzer):
        """Test cost estimation functionality."""
        # Sample deployment config
        deployment_config = {
            "service_type": "app_service",
            "environment_configs": {
                "production": {
                    "sku": "S1",
                    "database_tier": "Standard",
                    "enable_cdn": True,
                    "enable_monitoring": True
                }
            },
            "database": {"type": "postgresql"},
            "storage": {"type": "blob"}
        }

        # Get cost estimate
        estimate = analyzer.get_cost_estimate(deployment_config, "production")

        # Assertions
        assert estimate["environment"] == "production"
        assert estimate["monthly_estimate"] > 0
        assert "App Service" in estimate["breakdown"]
        assert "Database" in estimate["breakdown"]
        assert "CDN" in estimate["breakdown"]
        assert estimate["currency"] == "USD"

    @pytest.mark.asyncio
    async def test_invalid_project_path(self, analyzer):
        """Test handling of invalid project paths."""
        with pytest.raises(ValueError, match="Project path does not exist"):
            await analyzer.analyze_project("/non/existent/path")

    @pytest.mark.asyncio
    async def test_empty_project_directory(self, analyzer, tmp_path):
        """Test handling of empty project directories."""
        # Analyze empty directory
        analysis = await analyzer.analyze_project(str(tmp_path))

        # Should default to static project type
        assert analysis["project_type"] == "static"

    def test_dependency_parsing_edge_cases(self, analyzer, tmp_path):
        """Test dependency parsing with various edge cases."""
        # Test malformed package.json
        (tmp_path / "package.json").write_text("invalid json")

        # Should not crash, just skip dependency analysis
        with patch("azure_mcp.core.project_analyzer.logger") as mock_logger:
            dependencies = analyzer._get_dependencies(tmp_path)
            assert isinstance(dependencies, list)
            mock_logger.warning.assert_called()

    @pytest.mark.asyncio
    async def test_build_config_generation(self, analyzer):
        """Test build configuration generation for different project types."""
        # Test React build config
        react_config = await analyzer._generate_build_config("react", Path("/fake/path"))
        assert react_config["build_command"] == "npm run build"
        assert react_config["output_location"] == "build"

        # Test Django build config
        django_config = await analyzer._generate_build_config("python_django", Path("/fake/path"))
        assert "python manage.py" in django_config["start_command"]

        # Test Docker build config
        docker_config = await analyzer._generate_build_config("docker", Path("/fake/path"))
        assert docker_config["dockerfile"] == "Dockerfile"