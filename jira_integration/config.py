"""
Jira Integration Configuration
Configuration settings for Jira API integration
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings

class JiraSettings(BaseSettings):
    """Jira configuration settings"""
    
    # Jira instance settings
    domain: Optional[str] = None  # e.g., "your-domain.atlassian.net"
    email: Optional[str] = None
    api_token: Optional[str] = None
    
    # API version and endpoints
    api_version: str = "3"
    base_url: Optional[str] = None
    
    # Authentication method
    auth_type: str = "basic"  # "basic", "oauth2", "pat"
    
    # Rate limiting
    rate_limit: int = 60
    timeout: int = 30
    
    # Connection testing
    test_connection_on_startup: bool = True
    
    # Pagination defaults
    default_page_size: int = 50
    max_page_size: int = 100
    
    class Config:
        env_prefix = "JIRA_"
        case_sensitive = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.domain and not self.base_url:
            self.base_url = f"https://{self.domain}"

# Global settings instance
jira_settings = JiraSettings()

def get_jira_settings() -> JiraSettings:
    """Get Jira settings instance"""
    return jira_settings

# Authentication headers factory
def get_auth_headers(settings: JiraSettings = None) -> dict:
    """Generate authentication headers based on configuration"""
    if not settings:
        settings = get_jira_settings()
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    if settings.auth_type == "basic" and settings.email and settings.api_token:
        import base64
        credentials = f"{settings.email}:{settings.api_token}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        headers["Authorization"] = f"Basic {encoded_credentials}"
    
    return headers

# Jira API endpoints (relative to /rest/api/3)
JIRA_ENDPOINTS = {
    # Projects
    "projects_list": "/rest/api/3/project",
    "projects_search": "/rest/api/3/project/search",
    "project_get": "/rest/api/3/project/{projectIdOrKey}",
    "project_create": "/rest/api/3/project",
    "project_update": "/rest/api/3/project/{projectIdOrKey}",
    "project_delete": "/rest/api/3/project/{projectIdOrKey}",
    
    # Issues
    "issues_search": "/rest/api/3/search",
    "issue_get": "/rest/api/3/issue/{issueIdOrKey}",
    "issue_create": "/rest/api/3/issue",
    "issue_update": "/rest/api/3/issue/{issueIdOrKey}",
    "issue_delete": "/rest/api/3/issue/{issueIdOrKey}",
    "issue_transitions": "/rest/api/3/issue/{issueIdOrKey}/transitions",
    "issue_assign": "/rest/api/3/issue/{issueIdOrKey}/assignee",
    "issue_comments": "/rest/api/3/issue/{issueIdOrKey}/comment",
    "issue_worklog": "/rest/api/3/issue/{issueIdOrKey}/worklog",
    
    # Issue Types
    "issue_types": "/rest/api/3/issuetype",
    "project_issue_types": "/rest/api/3/issue/createmeta/{projectIdOrKey}/issuetypes",
    
    # Users
    "users_search": "/rest/api/3/user/search",
    "user_get": "/rest/api/3/user",
    "myself": "/rest/api/3/myself",
    
    # Status and Workflow
    "statuses": "/rest/api/3/status",
    "project_statuses": "/rest/api/3/project/{projectIdOrKey}/statuses",
    
    # Priority and Resolution
    "priorities": "/rest/api/3/priority",
    "resolutions": "/rest/api/3/resolution",
    
    # Components and Versions
    "project_components": "/rest/api/3/project/{projectIdOrKey}/components",
    "project_versions": "/rest/api/3/project/{projectIdOrKey}/versions",
}

# Error codes mapping
JIRA_ERROR_CODES = {
    400: "Bad Request - Invalid input",
    401: "Unauthorized - Authentication failed",
    403: "Forbidden - Insufficient permissions",
    404: "Not Found - Resource does not exist",
    409: "Conflict - Resource already exists",
    422: "Unprocessable Entity - Validation failed",
    429: "Too Many Requests - Rate limit exceeded",
    500: "Internal Server Error - Jira server error"
}
