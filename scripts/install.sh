#!/bin/bash

# Azure MCP Server Installation Script
# This script installs and configures the Azure MCP Server

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root"
   exit 1
fi

print_status "Azure MCP Server Installation"
print_status "=============================="

# Check Python version
print_step "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is required but not installed. Please install Python 3.9 or later."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
REQUIRED_VERSION="3.9"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 9) else 1)"; then
    print_error "Python 3.9 or later is required. Found: $PYTHON_VERSION"
    exit 1
fi

print_status "✅ Python $PYTHON_VERSION detected"

# Check Azure CLI
print_step "Checking Azure CLI..."
if ! command -v az &> /dev/null; then
    print_warning "Azure CLI not found. Installing Azure CLI..."

    # Install Azure CLI based on OS
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew update && brew install azure-cli
        else
            print_error "Homebrew not found. Please install Azure CLI manually: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
            exit 1
        fi
    else
        print_error "Unsupported OS. Please install Azure CLI manually: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
        exit 1
    fi
else
    print_status "✅ Azure CLI detected"
fi

# Create virtual environment
print_step "Creating Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_status "✅ Virtual environment created"
else
    print_status "✅ Virtual environment already exists"
fi

# Activate virtual environment
print_step "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_step "Upgrading pip..."
pip install --upgrade pip

# Install the package
print_step "Installing Azure MCP Server..."
pip install -e .

print_status "✅ Azure MCP Server installed successfully"

# Test installation
print_step "Testing installation..."
if azure-mcp --help &> /dev/null; then
    print_status "✅ Installation test passed"
else
    print_error "Installation test failed"
    exit 1
fi

# Check Azure authentication
print_step "Checking Azure authentication..."
if az account show &> /dev/null; then
    SUBSCRIPTION_NAME=$(az account show --query name -o tsv)
    SUBSCRIPTION_ID=$(az account show --query id -o tsv)
    print_status "✅ Azure CLI authenticated"
    print_status "   Subscription: $SUBSCRIPTION_NAME"
    print_status "   ID: $SUBSCRIPTION_ID"
else
    print_warning "Azure CLI not authenticated"
    print_warning "Run 'az login' to authenticate with Azure"
fi

# Test Azure MCP authentication
print_step "Testing Azure MCP authentication..."
if azure-mcp test-auth &> /dev/null; then
    print_status "✅ Azure MCP authentication test passed"
else
    print_warning "Azure MCP authentication test failed"
    print_warning "Make sure you're logged in to Azure CLI: az login"
fi

# Create example configuration
print_step "Creating example configuration..."
if [ ! -f "azure-mcp.toml" ]; then
    cp examples/azure-mcp.toml.example azure-mcp.toml
    print_status "✅ Example configuration created: azure-mcp.toml"
    print_status "   Customize this file for your project"
else
    print_status "✅ Configuration file already exists"
fi

# Installation complete
print_status ""
print_status "🎉 Installation Complete!"
print_status "========================"
print_status ""
print_status "Quick Start:"
print_status "1. Activate the virtual environment: source venv/bin/activate"
print_status "2. Test your project: azure-mcp validate-project /path/to/your/project"
print_status "3. Start the MCP server: azure-mcp serve"
print_status ""
print_status "For help and examples:"
print_status "- azure-mcp --help"
print_status "- Check the examples/ directory"
print_status "- Read the README.md file"
print_status ""

# Check if we're in a project directory
if [ -f "package.json" ] || [ -f "requirements.txt" ] || [ -f "pyproject.toml" ] || [ -f "*.csproj" ]; then
    print_status "🔍 Project detected in current directory!"
    print_status "   Run: azure-mcp validate-project ."
    print_status ""
fi

print_status "Happy deploying! 🚀"