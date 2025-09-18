# Contributing to Azure Developer MCP Server

Thank you for your interest in contributing to the Azure Developer MCP Server! This document provides guidelines and information for contributors.

## 🚀 Quick Start

### Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd azure.server
   ```

2. **Install development dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```

3. **Install pre-commit hooks**
   ```bash
   pre-commit install
   ```

4. **Run tests**
   ```bash
   pytest
   ```

## 📁 Project Structure

```
azure.server/
├── src/azure_mcp/           # Main package
│   ├── core/               # Core functionality
│   │   ├── auth.py         # Azure authentication
│   │   ├── azure_client.py # Azure service client
│   │   └── project_analyzer.py # Project analysis
│   ├── tools/              # MCP tools
│   │   ├── deploy_tool.py  # Deployment tool
│   │   ├── pipeline_tool.py # Pipeline management
│   │   └── manage_tool.py  # Resource management
│   ├── templates/          # Code generators
│   │   ├── bicep_generator.py # Bicep templates
│   │   └── pipeline_generator.py # CI/CD pipelines
│   └── utils/              # Utilities
├── tests/                  # Test suite
├── examples/               # Usage examples
├── scripts/                # Installation scripts
└── docs/                   # Documentation
```

## 🛠️ Development Guidelines

### Code Style

We use Python's standard tooling for code quality:

- **Black** for code formatting
- **isort** for import sorting
- **flake8** for linting
- **mypy** for type checking

Run all checks:
```bash
# Format code
black src/ tests/
isort src/ tests/

# Check linting
flake8 src/ tests/

# Type checking
mypy src/
```

### Type Hints

All code should include proper type hints:

```python
from typing import Dict, Any, Optional

async def create_resource(
    name: str,
    config: Dict[str, Any],
    tags: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """Create an Azure resource with the given configuration."""
    # Implementation
    pass
```

### Error Handling

Follow these patterns for error handling:

```python
import logging

logger = logging.getLogger(__name__)

async def azure_operation():
    try:
        # Azure operation
        result = await azure_client.create_resource()
        logger.info("Resource created successfully")
        return result
    except AzureError as e:
        logger.error(f"Azure operation failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise
```

### Testing

#### Unit Tests

Write comprehensive unit tests for all functionality:

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

from azure_mcp.core.project_analyzer import ProjectAnalyzer

class TestProjectAnalyzer:
    @pytest.fixture
    def analyzer(self):
        return ProjectAnalyzer()

    @pytest.mark.asyncio
    async def test_detect_react_project(self, analyzer, tmp_path):
        # Create test project structure
        (tmp_path / "package.json").write_text('{"dependencies": {"react": "^18.0.0"}}')
        (tmp_path / "src" / "App.js").touch()

        # Test detection
        analysis = await analyzer.analyze_project(str(tmp_path))
        assert analysis["project_type"] == "react"
```

#### Integration Tests

For Azure integration tests, use environment variables:

```python
import os
import pytest

@pytest.mark.skipif(
    not os.environ.get("AZURE_SUBSCRIPTION_ID"),
    reason="Azure credentials not available"
)
@pytest.mark.asyncio
async def test_azure_deployment():
    # Integration test with real Azure resources
    pass
```

## 🏗️ Adding New Features

### Adding a New Project Type

1. **Update project analyzer** (`src/azure_mcp/core/project_analyzer.py`):
   ```python
   self.project_types = {
       "new_framework": {
           "patterns": ["framework.config.js", "src/main.framework"],
           "dependencies": ["new-framework"],
           "service": "app_service",
           "runtime": "NODE|18-lts"
       }
   }
   ```

2. **Add build configuration**:
   ```python
   async def _generate_build_config(self, project_type: str, project_path: Path):
       if project_type == "new_framework":
           return {
               "build_command": "framework build",
               "output_location": "dist",
               "start_command": "framework start"
           }
   ```

3. **Update pipeline generator** (`src/azure_mcp/templates/pipeline_generator.py`):
   ```python
   # Add pipeline configuration for new framework
   ```

4. **Add tests**:
   ```python
   def test_detect_new_framework(self, analyzer, tmp_path):
       # Test project detection
       pass
   ```

### Adding a New Azure Service

1. **Extend Azure client** (`src/azure_mcp/core/azure_client.py`):
   ```python
   async def create_new_service(
       self,
       resource_group: str,
       name: str,
       config: Dict[str, Any]
   ) -> Dict[str, Any]:
       """Create a new Azure service."""
       # Implementation
       pass
   ```

2. **Update deployment tool** (`src/azure_mcp/tools/deploy_tool.py`):
   ```python
   # Add service to deployment plan generation
   ```

3. **Update Bicep generator** (`src/azure_mcp/templates/bicep_generator.py`):
   ```python
   def _generate_new_service_bicep(self, resource: Dict[str, Any]) -> str:
       """Generate Bicep template for new service."""
       # Implementation
       pass
   ```

## 📝 Documentation

### Code Documentation

Use Google-style docstrings:

```python
async def deploy_application(
    project_path: str,
    deployment_name: str,
    environment: str
) -> Dict[str, Any]:
    """Deploy an application to Azure.

    Args:
        project_path: Path to the project directory
        deployment_name: Name for the deployment
        environment: Target environment (dev/staging/production)

    Returns:
        Dictionary containing deployment results and resource information

    Raises:
        DeploymentError: If deployment fails
        ValidationError: If project validation fails
    """
```

### API Documentation

Update the README.md with new tool capabilities:

```markdown
### New Tool: azure_custom

Custom Azure operations for advanced use cases.

```python
{
    "tool": "azure_custom",
    "arguments": {
        "action": "custom_operation",
        "config": {
            "parameter": "value"
        }
    }
}
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=azure_mcp --cov-report=html

# Run specific test file
pytest tests/test_project_analyzer.py

# Run with Azure integration tests
AZURE_SUBSCRIPTION_ID=your-id pytest tests/integration/
```

### Test Categories

- **Unit tests**: Fast, isolated tests (`tests/unit/`)
- **Integration tests**: Tests with Azure services (`tests/integration/`)
- **End-to-end tests**: Full deployment scenarios (`tests/e2e/`)

## 🔄 Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feature/awesome-feature
   ```

2. **Make your changes**
   - Follow coding standards
   - Add tests for new functionality
   - Update documentation

3. **Run quality checks**
   ```bash
   # Format and lint
   black src/ tests/
   isort src/ tests/
   flake8 src/ tests/
   mypy src/

   # Run tests
   pytest
   ```

4. **Commit with conventional commits**
   ```bash
   git commit -m "feat: add support for new Azure service"
   git commit -m "fix: resolve authentication timeout issue"
   git commit -m "docs: update deployment examples"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/awesome-feature
   ```

### PR Requirements

- ✅ All tests pass
- ✅ Code coverage maintained (>90%)
- ✅ Documentation updated
- ✅ Type hints included
- ✅ Changelog entry added

## 🐛 Bug Reports

When reporting bugs, include:

1. **Environment information**
   ```bash
   azure-mcp version
   python --version
   az --version
   ```

2. **Steps to reproduce**
3. **Expected vs actual behavior**
4. **Error messages and logs**
5. **Minimal reproduction case**

## 💡 Feature Requests

For new features, provide:

1. **Use case description**
2. **Proposed API design**
3. **Implementation considerations**
4. **Breaking change assessment**

## 📋 Release Process

1. **Update version** in `src/azure_mcp/__init__.py`
2. **Update CHANGELOG.md**
3. **Create release PR**
4. **Tag release** after merge
5. **Publish to PyPI**

## 🤝 Community

- **Discussions**: GitHub Discussions for questions and ideas
- **Issues**: GitHub Issues for bugs and feature requests
- **Security**: Report security issues privately

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Azure Developer MCP Server! 🚀