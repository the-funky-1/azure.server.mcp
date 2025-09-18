"""Azure authentication management using credential chain."""

import logging
import os
from typing import Optional

from azure.identity import DefaultAzureCredential, AzureCliCredential
from azure.core.exceptions import ClientAuthenticationError
from azure.mgmt.resource import ResourceManagementClient

logger = logging.getLogger(__name__)


class AzureAuthManager:
    """Manages Azure authentication using credential chain."""

    def __init__(self):
        """Initialize the authentication manager."""
        self.credential = None
        self.subscription_id = None
        self._authenticated = False

    async def initialize(self) -> None:
        """Initialize Azure authentication."""
        try:
            logger.info("Initializing Azure authentication...")

            # Get subscription ID from environment or Azure CLI
            self.subscription_id = self._get_subscription_id()
            if not self.subscription_id:
                raise ValueError(
                    "No Azure subscription ID found. Please set AZURE_SUBSCRIPTION_ID "
                    "environment variable or ensure Azure CLI is logged in."
                )

            # Initialize credential chain
            self.credential = self._create_credential()

            # Validate authentication
            await self._validate_authentication()

            self._authenticated = True
            logger.info(f"Azure authentication successful. Subscription: {self.subscription_id}")

        except Exception as e:
            logger.error(f"Azure authentication failed: {e}")
            raise

    def _get_subscription_id(self) -> Optional[str]:
        """Get subscription ID from various sources."""
        # Try environment variable first
        subscription_id = os.environ.get("AZURE_SUBSCRIPTION_ID")
        if subscription_id:
            logger.info("Using subscription ID from AZURE_SUBSCRIPTION_ID environment variable")
            return subscription_id

        # Try Azure CLI
        try:
            import subprocess
            import json

            result = subprocess.run(
                ["az", "account", "show", "--query", "id", "-o", "json"],
                capture_output=True,
                text=True,
                check=True
            )
            subscription_id = json.loads(result.stdout.strip())
            logger.info("Using subscription ID from Azure CLI")
            return subscription_id

        except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
            logger.warning("Could not get subscription ID from Azure CLI")
            return None

    def _create_credential(self) -> DefaultAzureCredential:
        """Create Azure credential using credential chain."""
        # Prefer Azure CLI credential for local development
        try:
            # Test if Azure CLI credential works
            cli_credential = AzureCliCredential()
            # Try to get a token to validate
            cli_credential.get_token("https://management.azure.com/.default")
            logger.info("Using Azure CLI credential")
            return DefaultAzureCredential(exclude_environment_credential=False)

        except ClientAuthenticationError:
            logger.info("Azure CLI credential not available, using default credential chain")
            return DefaultAzureCredential()

    async def _validate_authentication(self) -> None:
        """Validate authentication by making a test API call."""
        try:
            # Create a resource management client to test authentication
            resource_client = ResourceManagementClient(
                credential=self.credential,
                subscription_id=self.subscription_id
            )

            # Try to list resource groups (this requires authentication)
            rg_list = list(resource_client.resource_groups.list())
            logger.info(f"Authentication validated. Found {len(rg_list)} resource groups")

        except Exception as e:
            raise ClientAuthenticationError(f"Authentication validation failed: {e}")

    def get_credential(self) -> DefaultAzureCredential:
        """Get the authenticated credential."""
        if not self._authenticated:
            raise RuntimeError("Authentication not initialized. Call initialize() first.")
        return self.credential

    def get_subscription_id(self) -> str:
        """Get the subscription ID."""
        if not self._authenticated:
            raise RuntimeError("Authentication not initialized. Call initialize() first.")
        return self.subscription_id

    def is_authenticated(self) -> bool:
        """Check if authentication is successful."""
        return self._authenticated