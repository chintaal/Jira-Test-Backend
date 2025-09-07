# Jira Integration Module

A modular Jira API orchestration middleware layer for the SpikedAI backend application. This module provides a complete abstraction layer over the Jira REST API v3, designed to not interfere with existing application code.

## Features

- 🔌 **Complete Jira API Integration** - Full coverage of projects, issues, metadata, and user operations
- 🚀 **FastAPI Router** - Ready-to-use REST endpoints for frontend consumption
- 🔄 **Async HTTP Client** - High-performance async communication with rate limiting
- 📝 **Pydantic Models** - Type-safe request/response validation
- 🏗️ **Modular Architecture** - Clean separation of concerns with service layer pattern
- ⚙️ **Flexible Configuration** - Environment-based configuration with sensible defaults
- 🛡️ **Error Handling** - Comprehensive error handling with proper HTTP status codes
- 📊 **Connection Health Checks** - Built-in connectivity testing and monitoring

## Quick Start

### 1. Environment Configuration

Create a `.env` file or set environment variables:

```bash
# Required
JIRA_DOMAIN=your-company.atlassian.net
JIRA_EMAIL=your-email@company.com
JIRA_API_TOKEN=your-api-token

# Optional
JIRA_AUTH_TYPE=basic  # or 'oauth'
JIRA_RATE_LIMIT=60    # requests per minute
JIRA_TIMEOUT=30       # seconds
JIRA_TEST_CONNECTION_ON_STARTUP=true
```

### 2. Integration with Existing FastAPI App

```python
from fastapi import FastAPI
from jira_integration import setup_jira_integration

# Your existing FastAPI app
app = FastAPI(title="SpikedAI Backend")

# Add Jira integration (doesn't touch existing code)
setup_jira_integration(app, prefix="/api/v1")

# Your existing routes continue to work unchanged
# New Jira routes available at /api/v1/jira/*
```

### 3. Direct Usage of Services

```python
from jira_integration.client import JiraClient
from jira_integration.services import JiraProjectService, JiraIssueService

async def example_usage():
    async with JiraClient() as client:
        # Project operations
        project_service = JiraProjectService(client)
        projects = await project_service.list_projects()
        
        # Issue operations
        issue_service = JiraIssueService(client)
        issues = await issue_service.search_issues({
            "jql": "project = PROJ AND status = 'Open'"
        })
```

## API Endpoints

Once integrated, the following endpoints become available:

### Health & Connection
- `GET /jira/health` - Test Jira connection

### Projects
- `GET /jira/projects` - List all projects
- `GET /jira/projects/{key}` - Get project details
- `POST /jira/projects` - Create new project
- `PUT /jira/projects/{key}` - Update project
- `DELETE /jira/projects/{key}` - Delete project

### Issues
- `POST /jira/issues/search` - Search issues with JQL
- `GET /jira/issues/{key}` - Get issue details
- `POST /jira/issues` - Create new issue
- `PUT /jira/issues/{key}` - Update issue
- `DELETE /jira/issues/{key}` - Delete issue
- `POST /jira/issues/{key}/transition` - Transition issue status
- `GET /jira/issues/{key}/transitions` - Get available transitions
- `PUT /jira/issues/{key}/assignee` - Assign issue
- `POST /jira/issues/{key}/comments` - Add comment
- `POST /jira/issues/{key}/worklog` - Add work log

### Metadata
- `GET /jira/metadata/issue-types` - Get issue types
- `GET /jira/metadata/priorities` - Get priorities
- `GET /jira/metadata/statuses` - Get statuses
- `GET /jira/metadata/resolutions` - Get resolutions
- `GET /jira/metadata/components` - Get project components
- `GET /jira/metadata/versions` - Get project versions

### Users
- `GET /jira/users/search` - Search users
- `GET /jira/users/me` - Get current user

## Module Structure

```
jira_integration/
├── __init__.py          # Module exports and version info
├── main.py             # Integration setup and lifecycle management
├── router.py           # FastAPI routes and endpoint definitions
├── client.py           # HTTP client with rate limiting and error handling
├── services.py         # Business logic layer (Projects, Issues, Metadata)
├── models.py           # Pydantic models for all API requests/responses
└── config.py           # Configuration management and settings
```

## Architecture Principles

### 1. **Non-Invasive Design**
- Completely separate module that doesn't modify existing code
- Can be added/removed without affecting other functionality
- Uses dependency injection for clean separation

### 2. **Service Layer Pattern**
- **Client Layer**: HTTP communication and connection management
- **Service Layer**: Business logic and Jira operations
- **Router Layer**: FastAPI endpoints and request/response handling
- **Model Layer**: Data validation and serialization

### 3. **Async-First**
- Built with async/await throughout
- Non-blocking HTTP operations
- Efficient resource utilization

### 4. **Error Handling Strategy**
- Custom `JiraAPIError` exception for API errors
- Proper HTTP status code mapping
- Detailed error messages with context
- Graceful degradation for non-critical failures

## Configuration Options

| Variable | Description | Default |
|----------|-------------|---------|
| `JIRA_DOMAIN` | Your Jira instance domain (required) | - |
| `JIRA_EMAIL` | Email for authentication (required) | - |
| `JIRA_API_TOKEN` | API token (required) | - |
| `JIRA_AUTH_TYPE` | Authentication type: `basic` or `oauth` | `basic` |
| `JIRA_RATE_LIMIT` | Requests per minute limit | `60` |
| `JIRA_TIMEOUT` | Request timeout in seconds | `30` |
| `JIRA_TEST_CONNECTION_ON_STARTUP` | Test connection during startup | `true` |

## Usage Examples

### Frontend Integration

The middleware provides REST endpoints that your frontend can consume directly:

```javascript
// List projects
const projects = await fetch('/api/v1/jira/projects').then(r => r.json());

// Search issues
const issues = await fetch('/api/v1/jira/issues/search', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        jql: 'project = MYPROJ AND status = "In Progress"',
        maxResults: 50
    })
}).then(r => r.json());

// Create issue
const newIssue = await fetch('/api/v1/jira/issues', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        fields: {
            project: { key: 'MYPROJ' },
            summary: 'New issue from frontend',
            description: 'Issue created through the API',
            issuetype: { name: 'Task' }
        }
    })
}).then(r => r.json());
```

### Advanced JQL Searches

```python
from jira_integration.models import IssueSearchRequest

# Complex search with multiple criteria
search_request = IssueSearchRequest(
    jql="project in (PROJ1, PROJ2) AND status changed during (-1w, now()) AND assignee = currentUser()",
    fields=["summary", "status", "assignee", "priority"],
    expand=["changelog"],
    maxResults=100
)

# Use via API endpoint
# POST /api/v1/jira/issues/search
```

### Bulk Operations

```python
async def bulk_update_issues(issue_keys: list, status: str):
    """Example of bulk operations using the service layer"""
    async with JiraClient() as client:
        issue_service = JiraIssueService(client)
        
        for issue_key in issue_keys:
            try:
                await issue_service.transition_issue(issue_key, {
                    "transition": {"name": status}
                })
            except JiraAPIError as e:
                print(f"Failed to update {issue_key}: {e}")
```

## Security Considerations

1. **API Token Security**: Store API tokens securely using environment variables
2. **Rate Limiting**: Built-in rate limiting prevents API abuse
3. **Input Validation**: All inputs validated using Pydantic models
4. **Error Information**: Error messages don't expose sensitive information

## Monitoring & Health Checks

```python
from jira_integration import get_jira_status

# Check integration status
status = get_jira_status()
print(f"Jira integration status: {status}")

# Health check endpoint
# GET /api/v1/jira/health
```

## Error Handling

The module provides comprehensive error handling:

```python
from jira_integration.client import JiraAPIError

try:
    # Jira operation
    pass
except JiraAPIError as e:
    print(f"Jira API Error: {e.message} (Status: {e.status_code})")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Requirements

- Python 3.8+
- FastAPI
- httpx
- pydantic
- pydantic-settings

Add to your existing `requirements.txt`:
```
httpx>=0.24.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
```

## License

This module is part of the SpikedAI backend application.

## Support

For issues or questions about the Jira integration module, please refer to the main SpikedAI backend documentation or contact the development team.
