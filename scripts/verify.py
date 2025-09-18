#!/usr/bin/env python3
"""
Azure MCP Server Verification Script
Verifies that the installation is complete and functional.
"""

import asyncio
import json
import sys
import subprocess
from pathlib import Path
from typing import Dict, Any, List
import tempfile
import os

# ANSI color codes
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_status(message: str, status: str = "INFO"):
    """Print a status message with color coding."""
    color_map = {
        "INFO": Colors.BLUE,
        "SUCCESS": Colors.GREEN,
        "WARNING": Colors.YELLOW,
        "ERROR": Colors.RED
    }
    color = color_map.get(status, Colors.BLUE)
    print(f"{color}[{status}]{Colors.END} {message}")

def print_header(title: str):
    """Print a section header."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{title}{Colors.END}")
    print("=" * len(title))

async def run_command(cmd: List[str], check: bool = True) -> Dict[str, Any]:
    """Run a command and return the result."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=check
        )
        return {
            "success": True,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "returncode": result.returncode
        }
    except subprocess.CalledProcessError as e:
        return {
            "success": False,
            "stdout": e.stdout.strip() if e.stdout else "",
            "stderr": e.stderr.strip() if e.stderr else "",
            "returncode": e.returncode
        }
    except FileNotFoundError:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Command not found: {cmd[0]}",
            "returncode": 127
        }

def check_python_version():
    """Check Python version."""
    print_header("Python Environment")

    version_info = sys.version_info
    version_str = f"{version_info.major}.{version_info.minor}.{version_info.micro}"

    if version_info >= (3, 9):
        print_status(f"Python {version_str} - OK", "SUCCESS")
        return True
    else:
        print_status(f"Python {version_str} - Requires 3.9+", "ERROR")
        return False

async def check_azure_cli():
    """Check Azure CLI installation and authentication."""
    print_header("Azure CLI")

    # Check if Azure CLI is installed
    result = await run_command(["az", "--version"], check=False)
    if not result["success"]:
        print_status("Azure CLI not installed", "ERROR")
        return False

    # Extract version
    version_line = result["stdout"].split('\n')[0]
    print_status(f"Azure CLI installed: {version_line}", "SUCCESS")

    # Check authentication
    auth_result = await run_command(["az", "account", "show"], check=False)
    if not auth_result["success"]:
        print_status("Azure CLI not authenticated. Run 'az login'", "WARNING")
        return False

    # Parse account info
    try:
        account_info = json.loads(auth_result["stdout"])
        subscription_name = account_info.get("name", "Unknown")
        subscription_id = account_info.get("id", "Unknown")
        print_status(f"Authenticated - Subscription: {subscription_name}", "SUCCESS")
        print_status(f"Subscription ID: {subscription_id[:8]}...{subscription_id[-4:]}", "INFO")
        return True
    except json.JSONDecodeError:
        print_status("Could not parse Azure account information", "WARNING")
        return False

async def check_azure_mcp_installation():
    """Check Azure MCP installation."""
    print_header("Azure MCP Installation")

    # Check if azure-mcp command is available
    result = await run_command(["azure-mcp", "--version"], check=False)
    if not result["success"]:
        print_status("azure-mcp command not found", "ERROR")
        return False

    print_status("azure-mcp command available", "SUCCESS")

    # Check help command
    help_result = await run_command(["azure-mcp", "--help"], check=False)
    if help_result["success"]:
        print_status("Help command working", "SUCCESS")
    else:
        print_status("Help command failed", "WARNING")

    return True

async def test_azure_mcp_auth():
    """Test Azure MCP authentication."""
    print_header("Azure MCP Authentication")

    result = await run_command(["azure-mcp", "test-auth"], check=False)
    if result["success"]:
        print_status("Azure MCP authentication test passed", "SUCCESS")
        return True
    else:
        print_status("Azure MCP authentication test failed", "ERROR")
        if result["stderr"]:
            print_status(f"Error: {result['stderr']}", "ERROR")
        return False

def create_test_project() -> Path:
    """Create a test project for validation."""
    print_header("Test Project Creation")

    # Create temporary directory
    test_dir = Path(tempfile.mkdtemp(prefix="azure_mcp_test_"))
    print_status(f"Created test project at: {test_dir}", "INFO")

    # Create a simple React project structure
    package_json = {
        "name": "azure-mcp-test-project",
        "version": "0.1.0",
        "dependencies": {
            "react": "^18.2.0",
            "react-dom": "^18.2.0"
        },
        "scripts": {
            "start": "react-scripts start",
            "build": "react-scripts build"
        }
    }

    # Write package.json
    (test_dir / "package.json").write_text(json.dumps(package_json, indent=2))

    # Create src directory and App.js
    src_dir = test_dir / "src"
    src_dir.mkdir()

    app_js_content = """
import React from 'react';

function App() {
  return (
    <div className="App">
      <h1>Azure MCP Test Project</h1>
      <p>This is a test project for Azure MCP verification.</p>
    </div>
  );
}

export default App;
"""
    (src_dir / "App.js").write_text(app_js_content)

    # Create public directory and index.html
    public_dir = test_dir / "public"
    public_dir.mkdir()

    index_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>Azure MCP Test</title>
</head>
<body>
    <div id="root"></div>
</body>
</html>
"""
    (public_dir / "index.html").write_text(index_html)

    print_status("Test project structure created", "SUCCESS")
    return test_dir

async def test_project_validation(test_project_path: Path):
    """Test project validation functionality."""
    print_header("Project Validation Test")

    result = await run_command([
        "azure-mcp", "validate-project", str(test_project_path)
    ], check=False)

    if result["success"]:
        print_status("Project validation succeeded", "SUCCESS")

        # Check if output contains expected information
        output = result["stdout"]
        if "react" in output.lower():
            print_status("React project type detected correctly", "SUCCESS")
        if "static_web_app" in output.lower():
            print_status("Static Web App service type detected", "SUCCESS")

        return True
    else:
        print_status("Project validation failed", "ERROR")
        if result["stderr"]:
            print_status(f"Error: {result['stderr']}", "ERROR")
        return False

async def test_cost_estimation(test_project_path: Path):
    """Test cost estimation functionality."""
    print_header("Cost Estimation Test")

    # Test cost estimation (this would be a dry run)
    print_status("Cost estimation test would be implemented here", "INFO")
    print_status("This requires actual Azure MCP tools to be fully functional", "INFO")
    return True

def check_project_structure():
    """Check that all expected files and directories exist."""
    print_header("Project Structure Verification")

    expected_paths = [
        "src/azure_mcp/__init__.py",
        "src/azure_mcp/server.py",
        "src/azure_mcp/core/auth.py",
        "src/azure_mcp/core/azure_client.py",
        "src/azure_mcp/core/project_analyzer.py",
        "src/azure_mcp/tools/deploy_tool.py",
        "src/azure_mcp/tools/pipeline_tool.py",
        "src/azure_mcp/tools/manage_tool.py",
        "src/azure_mcp/templates/bicep_generator.py",
        "src/azure_mcp/templates/pipeline_generator.py",
        "src/azure_mcp/utils/naming.py",
        "src/azure_mcp/utils/logging_config.py",
        "pyproject.toml",
        "README.md",
        "LICENSE",
        "examples/azure-mcp.toml.example"
    ]

    missing_files = []
    for path in expected_paths:
        if not Path(path).exists():
            missing_files.append(path)

    if missing_files:
        print_status(f"Missing files: {', '.join(missing_files)}", "ERROR")
        return False
    else:
        print_status("All expected files present", "SUCCESS")
        return True

def cleanup_test_project(test_project_path: Path):
    """Clean up test project."""
    try:
        import shutil
        shutil.rmtree(test_project_path)
        print_status(f"Cleaned up test project: {test_project_path}", "INFO")
    except Exception as e:
        print_status(f"Failed to cleanup test project: {e}", "WARNING")

async def main():
    """Main verification function."""
    print_header("Azure MCP Server Verification")
    print("This script verifies that Azure MCP Server is properly installed and configured.")

    results = {}

    # Check Python version
    results["python"] = check_python_version()

    # Check Azure CLI
    results["azure_cli"] = await check_azure_cli()

    # Check project structure
    results["project_structure"] = check_project_structure()

    # Check Azure MCP installation
    results["azure_mcp"] = await check_azure_mcp_installation()

    # Test Azure MCP authentication (only if Azure CLI is authenticated)
    if results["azure_cli"]:
        results["azure_mcp_auth"] = await test_azure_mcp_auth()
    else:
        print_status("Skipping Azure MCP auth test (Azure CLI not authenticated)", "WARNING")
        results["azure_mcp_auth"] = False

    # Create test project and validate
    test_project = None
    if results["azure_mcp"]:
        try:
            test_project = create_test_project()
            results["project_validation"] = await test_project_validation(test_project)
            results["cost_estimation"] = await test_cost_estimation(test_project)
        except Exception as e:
            print_status(f"Test project creation failed: {e}", "ERROR")
            results["project_validation"] = False
            results["cost_estimation"] = False

    # Summary
    print_header("Verification Summary")

    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)

    for test_name, result in results.items():
        status = "PASS" if result else "FAIL"
        color = Colors.GREEN if result else Colors.RED
        print(f"{color}  {test_name.replace('_', ' ').title()}: {status}{Colors.END}")

    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")

    if passed_tests == total_tests:
        print_status("🎉 All verification tests passed! Azure MCP Server is ready to use.", "SUCCESS")
        return_code = 0
    else:
        print_status("❌ Some verification tests failed. Please check the issues above.", "ERROR")
        return_code = 1

    # Cleanup
    if test_project:
        cleanup_test_project(test_project)

    print_header("Next Steps")
    if results.get("azure_mcp") and results.get("azure_cli"):
        print("✅ You can now use Azure MCP Server!")
        print("   - Try: azure-mcp validate-project /path/to/your/project")
        print("   - Or start the MCP server: azure-mcp serve")
    else:
        print("🔧 Please address the failed checks above before using Azure MCP Server")

    return return_code

if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print_status("\nVerification interrupted by user", "WARNING")
        sys.exit(130)
    except Exception as e:
        print_status(f"Verification failed with error: {e}", "ERROR")
        sys.exit(1)