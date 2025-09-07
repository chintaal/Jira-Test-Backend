"""
Jira Integration Main Module
Entry point for the Jira API orchestration middleware
"""
import logging
from typing import Optional
from fastapi import FastAPI
from contextlib import asynccontextmanager

from .router import router as jira_router
from .config import get_jira_settings
from .client import test_connection

logger = logging.getLogger(__name__)

# Global settings instance
jira_settings = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for Jira integration"""
    global jira_settings
    
    # Startup
    logger.info("Starting Jira integration...")
    try:
        jira_settings = get_jira_settings()
        logger.info(f"Jira integration configured for domain: {jira_settings.domain}")
        
        # Test connection on startup (optional)
        if jira_settings.test_connection_on_startup:
            connection_result = await test_connection()
            if connection_result["status"] == "success":
                logger.info("Jira connection test successful")
            else:
                logger.warning(f"Jira connection test failed: {connection_result.get('error')}")
        
    except Exception as e:
        logger.error(f"Failed to initialize Jira integration: {e}")
        # Don't fail the entire app startup, just log the error
    
    yield
    
    # Shutdown
    logger.info("Shutting down Jira integration...")

def setup_jira_integration(app: FastAPI, prefix: str = "/api/v1") -> None:
    """
    Setup Jira integration with the main FastAPI app
    
    Args:
        app: FastAPI application instance
        prefix: API prefix for Jira routes (default: "/api/v1")
    """
    try:
        # Include the Jira router with the specified prefix
        app.include_router(jira_router, prefix=prefix)
        
        logger.info(f"Jira integration router added with prefix: {prefix}")
        
    except Exception as e:
        logger.error(f"Failed to setup Jira integration: {e}")
        raise

def get_jira_status() -> dict:
    """
    Get current status of Jira integration
    
    Returns:
        dict: Status information including configuration and connection state
    """
    global jira_settings
    
    if not jira_settings:
        return {
            "status": "not_configured",
            "message": "Jira integration not initialized"
        }
    
    return {
        "status": "configured",
        "domain": jira_settings.domain,
        "auth_type": jira_settings.auth_type,
        "rate_limit": jira_settings.rate_limit_per_minute,
        "timeout": jira_settings.timeout_seconds
    }

# Export main components for easy importing
__all__ = [
    "jira_router",
    "setup_jira_integration", 
    "get_jira_status",
    "lifespan"
]
