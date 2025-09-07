"""
Jira Integration Module
API orchestration middleware for Jira REST API v3

This module provides a complete middleware layer for integrating with Jira API,
designed to be modular and not interfere with existing application code.

Usage:
    from jira_integration import setup_jira_integration
    
    app = FastAPI()
    setup_jira_integration(app)

Components:
    - router: FastAPI router with all Jira endpoints
    - client: HTTP client for Jira API communication
    - services: Business logic layer for Jira operations
    - models: Pydantic models for request/response validation
    - config: Configuration management
"""

from .main import setup_jira_integration, get_jira_status, jira_router
from .config import get_jira_settings
from .models import (
    JiraProject, JiraIssue, JiraUser,
    CreateProjectRequest, CreateIssueRequest, 
    IssueSearchRequest, ConnectionTestResponse
)

__version__ = "1.0.0"
__author__ = "SpikedAI"

# Main exports for easy integration
__all__ = [
    # Main integration functions
    "setup_jira_integration",
    "get_jira_status", 
    "jira_router",
    
    # Configuration
    "get_jira_settings",
    
    # Core models
    "JiraProject",
    "JiraIssue", 
    "JiraUser",
    "CreateProjectRequest",
    "CreateIssueRequest",
    "IssueSearchRequest",
    "ConnectionTestResponse",
    
    # Module info
    "__version__",
    "__author__"
]
