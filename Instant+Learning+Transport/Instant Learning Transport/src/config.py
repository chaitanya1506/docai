"""
Configuration management for Document AI Transport System.
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class InstanceConfig:
    """Configuration for a Document AI instance."""
    base_url: str
    oauth_url: str
    client_id: str
    client_secret: str
    schema_id: Optional[str] = None
    schema_version_id: Optional[str] = None
    file_id: Optional[str] = None


@dataclass
class AppConfig:
    """Application configuration."""
    instance1: InstanceConfig
    instance2: InstanceConfig
    document_id: str
    document_ai_path: str = "/document-ai/v1"


def load_config() -> AppConfig:
    """
    Load configuration from environment variables.
    
    Returns:
        AppConfig: Application configuration
        
    Raises:
        ValueError: If required environment variables are missing
    """
    # Required environment variables for instance configuration
    required_vars = [
        "INSTANCE1_BASE_URL",
        "INSTANCE1_OAUTH_URL",
        "INSTANCE1_CLIENT_ID",
        "INSTANCE1_CLIENT_SECRET",
        "INSTANCE2_BASE_URL",
        "INSTANCE2_OAUTH_URL",
        "INSTANCE2_CLIENT_ID",
        "INSTANCE2_CLIENT_SECRET",
    ]
    
    # Optional for single document mode
    # DOCUMENT_ID, INSTANCE2_SCHEMA_ID, INSTANCE2_SCHEMA_VERSION_ID
    
    # Check for missing variables
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}\n"
            f"Please create a .env file based on .env.example"
        )
    
    # Create instance configurations
    instance1 = InstanceConfig(
        base_url=os.getenv("INSTANCE1_BASE_URL"),
        oauth_url=os.getenv("INSTANCE1_OAUTH_URL"),
        client_id=os.getenv("INSTANCE1_CLIENT_ID"),
        client_secret=os.getenv("INSTANCE1_CLIENT_SECRET"),
    )
    
    instance2 = InstanceConfig(
        base_url=os.getenv("INSTANCE2_BASE_URL"),
        oauth_url=os.getenv("INSTANCE2_OAUTH_URL"),
        client_id=os.getenv("INSTANCE2_CLIENT_ID"),
        client_secret=os.getenv("INSTANCE2_CLIENT_SECRET"),
        schema_id=os.getenv("INSTANCE2_SCHEMA_ID"),
        schema_version_id=os.getenv("INSTANCE2_SCHEMA_VERSION_ID"),
    )
    
    # Create application configuration
    config = AppConfig(
        instance1=instance1,
        instance2=instance2,
        document_id=os.getenv("DOCUMENT_ID"),
        document_ai_path=os.getenv("DOCUMENT_AI_PATH", "/document-ai/v1"),
    )
    
    return config


def validate_config(config: AppConfig) -> None:
    """
    Validate configuration values.
    
    Args:
        config: Application configuration
        
    Raises:
        ValueError: If configuration is invalid
    """
    # Validate URLs
    for instance_name, instance in [("Instance 1", config.instance1), ("Instance 2", config.instance2)]:
        if not instance.base_url.startswith(("http://", "https://")):
            raise ValueError(f"{instance_name} base_url must start with http:// or https://")
        if not instance.oauth_url.startswith(("http://", "https://")):
            raise ValueError(f"{instance_name} oauth_url must start with http:// or https://")
    
    # Validate document ID is not empty
    if not config.document_id.strip():
        raise ValueError("Document ID cannot be empty")
    
    # Validate schema ID and schema version ID for instance 2
    if not config.instance2.schema_id or not config.instance2.schema_id.strip():
        raise ValueError("Instance 2 schema_id is required")
    if not config.instance2.schema_version_id or not config.instance2.schema_version_id.strip():
        raise ValueError("Instance 2 schema_version_id is required")
