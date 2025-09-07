"""
Jira Integration Router
FastAPI router for Jira API orchestration middleware
"""
import logging
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse

from .client import JiraClient, test_connection, JiraAPIError
from .services import JiraProjectService, JiraIssueService, JiraMetadataService
from .models import (
    JiraProject, JiraIssue, CreateProjectRequest, UpdateProjectRequest,
    CreateIssueRequest, UpdateIssueRequest, IssueSearchRequest,
    TransitionIssueRequest, AddCommentRequest, AddWorklogRequest,
    ProjectCreatedResponse, IssueCreatedResponse, IssueSearchResponse,
    ConnectionTestResponse
)

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/jira", tags=["Jira Integration"])

# Dependency to get Jira client
async def get_jira_client() -> JiraClient:
    """Dependency to provide Jira client"""
    return JiraClient()

# Connection and Health Check Endpoints
@router.get("/health", response_model=ConnectionTestResponse)
async def health_check():
    """Test Jira API connection and return status"""
    try:
        result = await test_connection()
        return ConnectionTestResponse(**result)
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return ConnectionTestResponse(
            status="error",
            error=str(e)
        )

# Project Endpoints
@router.get("/projects", response_model=List[JiraProject])
async def list_projects(
    expand: Optional[str] = Query(None, description="Comma-separated fields to expand"),
    recent: bool = Query(False, description="Get recently accessed projects"),
    search: Optional[str] = Query(None, description="Search query for projects"),
    max_results: Optional[int] = Query(None, le=100, description="Maximum results")
):
    """List all accessible projects"""
    try:
        async with JiraClient() as client:
            service = JiraProjectService(client)
            
            expand_list = expand.split(",") if expand else None
            
            projects = await service.list_projects(
                expand=expand_list,
                recent=recent,
                search_query=search,
                max_results=max_results
            )
            return projects
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to list projects: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/projects/{project_key}", response_model=JiraProject)
async def get_project(
    project_key: str,
    expand: Optional[str] = Query(None, description="Comma-separated fields to expand")
):
    """Get project details by key or ID"""
    try:
        async with JiraClient() as client:
            service = JiraProjectService(client)
            
            expand_list = expand.split(",") if expand else None
            
            project = await service.get_project(project_key, expand=expand_list)
            return project
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get project {project_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/projects", response_model=ProjectCreatedResponse)
async def create_project(project_request: CreateProjectRequest):
    """Create a new project"""
    try:
        async with JiraClient() as client:
            service = JiraProjectService(client)
            
            result = await service.create_project(project_request)
            return result
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to create project: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/projects/{project_key}", response_model=JiraProject)
async def update_project(project_key: str, project_request: UpdateProjectRequest):
    """Update an existing project"""
    try:
        async with JiraClient() as client:
            service = JiraProjectService(client)
            
            project = await service.update_project(project_key, project_request)
            return project
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to update project {project_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/projects/{project_key}")
async def delete_project(project_key: str):
    """Delete a project"""
    try:
        async with JiraClient() as client:
            service = JiraProjectService(client)
            
            await service.delete_project(project_key)
            return {"message": f"Project {project_key} deleted successfully"}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to delete project {project_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Issue Endpoints
@router.post("/issues/search", response_model=IssueSearchResponse)
async def search_issues(search_request: IssueSearchRequest):
    """Search for issues using JQL or filters"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            result = await service.search_issues(search_request)
            return result
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to search issues: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/issues/{issue_key}", response_model=JiraIssue)
async def get_issue(
    issue_key: str,
    expand: Optional[str] = Query(None, description="Comma-separated fields to expand")
):
    """Get issue details by key or ID"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            expand_list = expand.split(",") if expand else None
            
            issue = await service.get_issue(issue_key, expand=expand_list)
            return issue
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/issues", response_model=IssueCreatedResponse)
async def create_issue(issue_request: CreateIssueRequest):
    """Create a new issue"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            result = await service.create_issue(issue_request)
            return result
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to create issue: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/issues/{issue_key}")
async def update_issue(issue_key: str, issue_request: UpdateIssueRequest):
    """Update an existing issue"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            await service.update_issue(issue_key, issue_request)
            return {"message": f"Issue {issue_key} updated successfully"}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to update issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/issues/{issue_key}")
async def delete_issue(issue_key: str):
    """Delete an issue"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            await service.delete_issue(issue_key)
            return {"message": f"Issue {issue_key} deleted successfully"}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to delete issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/issues/{issue_key}/transition")
async def transition_issue(issue_key: str, transition_request: TransitionIssueRequest):
    """Transition an issue to a new status"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            await service.transition_issue(issue_key, transition_request)
            return {"message": f"Issue {issue_key} transitioned successfully"}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to transition issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/issues/{issue_key}/transitions")
async def get_issue_transitions(issue_key: str):
    """Get available transitions for an issue"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            transitions = await service.get_issue_transitions(issue_key)
            return {"transitions": transitions}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get transitions for issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/issues/{issue_key}/assignee")
async def assign_issue(issue_key: str, assignee_account_id: str):
    """Assign an issue to a user"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            await service.assign_issue(issue_key, assignee_account_id)
            return {"message": f"Issue {issue_key} assigned successfully"}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to assign issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/issues/{issue_key}/comments")
async def add_comment(issue_key: str, comment_request: AddCommentRequest):
    """Add a comment to an issue"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            result = await service.add_comment(issue_key, comment_request)
            return result
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to add comment to issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/issues/{issue_key}/worklog")
async def add_worklog(issue_key: str, worklog_request: AddWorklogRequest):
    """Add a worklog entry to an issue"""
    try:
        async with JiraClient() as client:
            service = JiraIssueService(client)
            
            result = await service.add_worklog(issue_key, worklog_request)
            return result
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to add worklog to issue {issue_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Metadata Endpoints
@router.get("/metadata/issue-types")
async def get_issue_types(project_key: Optional[str] = Query(None)):
    """Get issue types (optionally for a specific project)"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            issue_types = await service.get_issue_types(project_key)
            return {"issueTypes": issue_types}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get issue types: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/priorities")
async def get_priorities():
    """Get issue priorities"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            priorities = await service.get_priorities()
            return {"priorities": priorities}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get priorities: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/statuses")
async def get_statuses(project_key: Optional[str] = Query(None)):
    """Get statuses (optionally for a specific project)"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            statuses = await service.get_statuses(project_key)
            return {"statuses": statuses}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get statuses: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/resolutions")
async def get_resolutions():
    """Get issue resolutions"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            resolutions = await service.get_resolutions()
            return {"resolutions": resolutions}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get resolutions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/components")
async def get_project_components(project_key: str = Query(..., description="Project key")):
    """Get components for a project"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            components = await service.get_project_components(project_key)
            return {"components": components}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get components for project {project_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/versions")
async def get_project_versions(project_key: str = Query(..., description="Project key")):
    """Get versions for a project"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            versions = await service.get_project_versions(project_key)
            return {"versions": versions}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get versions for project {project_key}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/users/search")
async def search_users(
    query: str = Query(..., description="Search query for users"),
    max_results: int = Query(50, le=1000, description="Maximum results")
):
    """Search for users"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            users = await service.search_users(query, max_results)
            return {"users": users}
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to search users: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/users/me")
async def get_current_user():
    """Get current authenticated user info"""
    try:
        async with JiraClient() as client:
            service = JiraMetadataService(client)
            
            user = await service.get_current_user()
            return user
    except JiraAPIError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Failed to get current user: {e}")
        raise HTTPException(status_code=500, detail=str(e))
