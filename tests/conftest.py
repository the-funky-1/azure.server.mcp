"""Pytest configuration and fixtures."""

import os
import pytest
from unittest.mock import MagicMock, AsyncMock

# Skip integration tests by default unless Azure credentials are available
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test requiring Azure credentials"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to skip integration tests without credentials."""
    if not os.environ.get("AZURE_SUBSCRIPTION_ID"):
        skip_integration = pytest.mark.skip(reason="Azure credentials not available")
        for item in items:
            if "integration" in item.keywords:
                item.add_marker(skip_integration)


@pytest.fixture
def mock_azure_credential():
    """Mock Azure credential for testing."""
    mock_cred = MagicMock()
    mock_cred.get_token.return_value = MagicMock(token="fake-token")
    return mock_cred


@pytest.fixture
def mock_azure_client():
    """Mock Azure service client for testing."""
    mock_client = MagicMock()

    # Mock common Azure operations
    mock_client.create_resource_group = AsyncMock(return_value={
        "name": "test-rg",
        "location": "eastus",
        "id": "/subscriptions/123/resourceGroups/test-rg"
    })

    mock_client.create_app_service_plan = AsyncMock(return_value={
        "name": "test-asp",
        "id": "/subscriptions/123/resourceGroups/test-rg/providers/Microsoft.Web/serverfarms/test-asp",
        "sku": "F1"
    })

    mock_client.create_web_app = AsyncMock(return_value={
        "name": "test-app",
        "id": "/subscriptions/123/resourceGroups/test-rg/providers/Microsoft.Web/sites/test-app",
        "default_host_name": "test-app.azurewebsites.net"
    })

    return mock_client


@pytest.fixture
def sample_react_project(tmp_path):
    """Create a sample React project structure for testing."""
    import json

    # Create package.json
    package_json = {
        "name": "test-react-app",
        "version": "0.1.0",
        "dependencies": {
            "react": "^18.2.0",
            "react-dom": "^18.2.0"
        },
        "scripts": {
            "start": "react-scripts start",
            "build": "react-scripts build",
            "test": "react-scripts test"
        }
    }

    (tmp_path / "package.json").write_text(json.dumps(package_json, indent=2))

    # Create src directory and files
    src_dir = tmp_path / "src"
    src_dir.mkdir()

    (src_dir / "App.js").write_text("""
import React from 'react';

function App() {
  return (
    <div className="App">
      <h1>Hello World</h1>
    </div>
  );
}

export default App;
""")

    (src_dir / "index.js").write_text("""
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
""")

    # Create public directory
    public_dir = tmp_path / "public"
    public_dir.mkdir()

    (public_dir / "index.html").write_text("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>Test React App</title>
</head>
<body>
    <div id="root"></div>
</body>
</html>
""")

    return tmp_path


@pytest.fixture
def sample_nodejs_project(tmp_path):
    """Create a sample Node.js API project structure for testing."""
    import json

    # Create package.json
    package_json = {
        "name": "test-api",
        "version": "1.0.0",
        "main": "server.js",
        "dependencies": {
            "express": "^4.18.0",
            "cors": "^2.8.5"
        },
        "scripts": {
            "start": "node server.js",
            "dev": "nodemon server.js"
        }
    }

    (tmp_path / "package.json").write_text(json.dumps(package_json, indent=2))

    # Create server.js
    (tmp_path / "server.js").write_text("""
const express = require('express');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());

app.get('/', (req, res) => {
    res.json({ message: 'Hello World' });
});

app.get('/api/health', (req, res) => {
    res.json({ status: 'healthy' });
});

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
""")

    return tmp_path


@pytest.fixture
def sample_python_project(tmp_path):
    """Create a sample Python Django project structure for testing."""

    # Create requirements.txt
    (tmp_path / "requirements.txt").write_text("""
Django>=4.2.0
psycopg2-binary>=2.9.0
gunicorn>=20.1.0
""")

    # Create manage.py
    (tmp_path / "manage.py").write_text("""
#!/usr/bin/env python
import os
import sys

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable?"
        ) from exc
    execute_from_command_line(sys.argv)
""")

    return tmp_path