"""
Jira Service Layer
High-level service functions for Jira operations
"""
import logging
from typing import List, Dict, Optional, Any
from datetime import datetime

from .client import JiraClient, paginated_request, JIRA_ENDPOINTS
from .models import (
    JiraProject, JiraIssue, CreateProjectRequest, UpdateProjectRequest,
    CreateIssueRequest, UpdateIssueRequest, IssueSearchRequest,
    TransitionIssueRequest, AddCommentRequest, AddWorklogRequest,
    ProjectCreatedResponse, IssueCreatedResponse, IssueSearchResponse
)

logger = logging.getLogger(__name__)

class JiraProjectService:
    """Service for Jira project operations"""
    
    def __init__(self, client: JiraClient):
        self.client = client
    
    async def list_projects(
        self, 
        expand: List[str] = None,
        recent: bool = False,
        search_query: str = None,
        max_results: int = None
    ) -> List[JiraProject]:
        """List all projects accessible to the user"""
        if recent:
            endpoint = JIRA_ENDPOINTS["projects_search"]  # Use search for recent
            params = {"orderBy": "lastIssueUpdatedTime"}
        elif search_query:
            endpoint = JIRA_ENDPOINTS["projects_search"]
            params = {"query": search_query}
        else:
            endpoint = JIRA_ENDPOINTS["projects_list"]
            params = {}
        
        if expand:
            params["expand"] = ",".join(expand)
        
        try:
            if search_query or recent:
                # Use paginated search
                results = await paginated_request(
                    self.client, endpoint, params, max_results
                )
                if isinstance(results, dict) and "values" in results:
                    projects_data = results["values"]
                else:
                    projects_data = results
            else:
                # Direct list
                projects_data = await self.client.get(endpoint, params)
                if not isinstance(projects_data, list):
                    projects_data = projects_data.get("values", [])
            
            return [JiraProject(**project) for project in projects_data]
        except Exception as e:
            logger.error(f"Failed to list projects: {e}")
            raise
    
    async def get_project(self, project_key: str, expand: List[str] = None) -> JiraProject:
        """Get project details by key or ID"""
        params = {}
        if expand:
            params["expand"] = ",".join(expand)
        
        project_data = await self.client.get(
            JIRA_ENDPOINTS["project_get"], 
            params=params,
            projectIdOrKey=project_key
        )
        return JiraProject(**project_data)
    
    async def create_project(self, project_request: CreateProjectRequest) -> ProjectCreatedResponse:
        """Create a new project"""
        project_data = project_request.dict(exclude_none=True)
        
        result = await self.client.post(
            JIRA_ENDPOINTS["project_create"],
            data=project_data
        )
        return ProjectCreatedResponse(**result)
    
    async def update_project(
        self, 
        project_key: str, 
        project_request: UpdateProjectRequest
    ) -> JiraProject:
        """Update an existing project"""
        update_data = project_request.dict(exclude_none=True)
        
        result = await self.client.put(
            JIRA_ENDPOINTS["project_update"],
            data=update_data,
            projectIdOrKey=project_key
        )
        return JiraProject(**result)
    
    async def delete_project(self, project_key: str) -> bool:
        """Delete a project"""
        await self.client.delete(
            JIRA_ENDPOINTS["project_delete"],
            projectIdOrKey=project_key
        )
        return True

class JiraIssueService:
    """Service for Jira issue operations"""
    
    def __init__(self, client: JiraClient):
        self.client = client
    
    async def search_issues(self, search_request: IssueSearchRequest) -> IssueSearchResponse:
        """Search for issues using JQL or filters"""
        # Build JQL query if not provided
        jql_parts = []
        
        if search_request.jql:
            jql_parts.append(search_request.jql)
        else:
            # Build JQL from filters
            if search_request.projectKeys:
                projects = " OR ".join([f'project = "{key}"' for key in search_request.projectKeys])
                jql_parts.append(f"({projects})")
            
            if search_request.issueTypes:
                types = " OR ".join([f'issuetype = "{t}"' for t in search_request.issueTypes])
                jql_parts.append(f"({types})")
            
            if search_request.statuses:
                statuses = " OR ".join([f'status = "{s}"' for s in search_request.statuses])
                jql_parts.append(f"({statuses})")
            
            if search_request.assignees:
                assignees = " OR ".join([f'assignee = "{a}"' for a in search_request.assignees])
                jql_parts.append(f"({assignees})")
            
            if search_request.labels:
                labels = " AND ".join([f'labels = "{l}"' for l in search_request.labels])
                jql_parts.append(f"({labels})")
            
            if search_request.createdAfter:
                jql_parts.append(f'created >= "{search_request.createdAfter}"')
            
            if search_request.createdBefore:
                jql_parts.append(f'created <= "{search_request.createdBefore}"')
            
            if search_request.updatedAfter:
                jql_parts.append(f'updated >= "{search_request.updatedAfter}"')
            
            if search_request.updatedBefore:
                jql_parts.append(f'updated <= "{search_request.updatedBefore}"')
        
        jql = " AND ".join(jql_parts) if jql_parts else "project is not EMPTY"
        
        params = {
            "jql": jql,
            "startAt": search_request.startAt,
            "maxResults": search_request.maxResults,
            "expand": ",".join(search_request.expand) if search_request.expand else "",
        }
        
        if search_request.orderBy:
            jql += f" ORDER BY {search_request.orderBy}"
            params["jql"] = jql
        
        result = await self.client.get(JIRA_ENDPOINTS["issues_search"], params=params)
        return IssueSearchResponse(**result)
    
    async def get_issue(self, issue_key: str, expand: List[str] = None) -> JiraIssue:
        """Get issue details by key or ID"""
        params = {}
        if expand:
            params["expand"] = ",".join(expand)
        
        issue_data = await self.client.get(
            JIRA_ENDPOINTS["issue_get"],
            params=params,
            issueIdOrKey=issue_key
        )
        return JiraIssue(**issue_data)
    
    async def create_issue(self, issue_request: CreateIssueRequest) -> IssueCreatedResponse:
        """Create a new issue"""
        # Build fields object
        fields = {
            "summary": issue_request.summary,
            "project": {"key": issue_request.projectKey},
            "issuetype": {"id": issue_request.issueTypeId}
        }
        
        if issue_request.description:
            fields["description"] = issue_request.description
        
        if issue_request.assigneeAccountId:
            fields["assignee"] = {"accountId": issue_request.assigneeAccountId}
        
        if issue_request.reporterAccountId:
            fields["reporter"] = {"accountId": issue_request.reporterAccountId}
        
        if issue_request.priorityId:
            fields["priority"] = {"id": issue_request.priorityId}
        
        if issue_request.components:
            fields["components"] = [{"id": comp_id} for comp_id in issue_request.components]
        
        if issue_request.fixVersions:
            fields["fixVersions"] = [{"id": ver_id} for ver_id in issue_request.fixVersions]
        
        if issue_request.labels:
            fields["labels"] = issue_request.labels
        
        if issue_request.duedate:
            fields["duedate"] = issue_request.duedate
        
        if issue_request.parentKey:
            fields["parent"] = {"key": issue_request.parentKey}
        
        # Add custom fields
        if issue_request.customFields:
            fields.update(issue_request.customFields)
        
        create_data = {"fields": fields}
        
        result = await self.client.post(
            JIRA_ENDPOINTS["issue_create"],
            data=create_data
        )
        return IssueCreatedResponse(**result)
    
    async def update_issue(self, issue_key: str, issue_request: UpdateIssueRequest) -> bool:
        """Update an existing issue"""
        fields = {}
        
        if issue_request.summary is not None:
            fields["summary"] = issue_request.summary
        
        if issue_request.description is not None:
            fields["description"] = issue_request.description
        
        if issue_request.assigneeAccountId is not None:
            fields["assignee"] = {"accountId": issue_request.assigneeAccountId}
        
        if issue_request.priorityId is not None:
            fields["priority"] = {"id": issue_request.priorityId}
        
        if issue_request.components is not None:
            fields["components"] = [{"id": comp_id} for comp_id in issue_request.components]
        
        if issue_request.fixVersions is not None:
            fields["fixVersions"] = [{"id": ver_id} for ver_id in issue_request.fixVersions]
        
        if issue_request.labels is not None:
            fields["labels"] = issue_request.labels
        
        if issue_request.duedate is not None:
            fields["duedate"] = issue_request.duedate
        
        if issue_request.customFields:
            fields.update(issue_request.customFields)
        
        if fields:
            update_data = {"fields": fields}
            await self.client.put(
                JIRA_ENDPOINTS["issue_update"],
                data=update_data,
                issueIdOrKey=issue_key
            )
        
        return True
    
    async def delete_issue(self, issue_key: str) -> bool:
        """Delete an issue"""
        await self.client.delete(
            JIRA_ENDPOINTS["issue_delete"],
            issueIdOrKey=issue_key
        )
        return True
    
    async def transition_issue(
        self, 
        issue_key: str, 
        transition_request: TransitionIssueRequest
    ) -> bool:
        """Transition an issue to a new status"""
        transition_data = {
            "transition": {"id": transition_request.transitionId}
        }
        
        if transition_request.fields:
            transition_data["fields"] = transition_request.fields
        
        if transition_request.comment:
            transition_data["update"] = {
                "comment": [{"add": {"body": transition_request.comment}}]
            }
        
        await self.client.post(
            JIRA_ENDPOINTS["issue_transitions"],
            data=transition_data,
            issueIdOrKey=issue_key
        )
        return True
    
    async def get_issue_transitions(self, issue_key: str) -> List[Dict]:
        """Get available transitions for an issue"""
        result = await self.client.get(
            JIRA_ENDPOINTS["issue_transitions"],
            issueIdOrKey=issue_key
        )
        return result.get("transitions", [])
    
    async def assign_issue(self, issue_key: str, assignee_account_id: str) -> bool:
        """Assign an issue to a user"""
        assign_data = {"accountId": assignee_account_id}
        
        await self.client.put(
            JIRA_ENDPOINTS["issue_assign"],
            data=assign_data,
            issueIdOrKey=issue_key
        )
        return True
    
    async def add_comment(self, issue_key: str, comment_request: AddCommentRequest) -> Dict:
        """Add a comment to an issue"""
        comment_data = {"body": comment_request.body}
        
        if comment_request.visibility:
            comment_data["visibility"] = comment_request.visibility
        
        result = await self.client.post(
            JIRA_ENDPOINTS["issue_comments"],
            data=comment_data,
            issueIdOrKey=issue_key
        )
        return result
    
    async def add_worklog(self, issue_key: str, worklog_request: AddWorklogRequest) -> Dict:
        """Add a worklog entry to an issue"""
        worklog_data = {"timeSpent": worklog_request.timeSpent}
        
        if worklog_request.comment:
            worklog_data["comment"] = worklog_request.comment
        
        if worklog_request.started:
            worklog_data["started"] = worklog_request.started
        else:
            worklog_data["started"] = datetime.now().isoformat()
        
        if worklog_request.visibility:
            worklog_data["visibility"] = worklog_request.visibility
        
        result = await self.client.post(
            JIRA_ENDPOINTS["issue_worklog"],
            data=worklog_data,
            issueIdOrKey=issue_key
        )
        return result

class JiraMetadataService:
    """Service for Jira metadata operations"""
    
    def __init__(self, client: JiraClient):
        self.client = client
    
    async def get_issue_types(self, project_key: str = None) -> List[Dict]:
        """Get issue types (optionally for a specific project)"""
        if project_key:
            result = await self.client.get(
                JIRA_ENDPOINTS["project_issue_types"],
                projectIdOrKey=project_key
            )
            return result.get("values", [])
        else:
            return await self.client.get(JIRA_ENDPOINTS["issue_types"])
    
    async def get_priorities(self) -> List[Dict]:
        """Get issue priorities"""
        return await self.client.get(JIRA_ENDPOINTS["priorities"])
    
    async def get_resolutions(self) -> List[Dict]:
        """Get issue resolutions"""
        return await self.client.get(JIRA_ENDPOINTS["resolutions"])
    
    async def get_statuses(self, project_key: str = None) -> List[Dict]:
        """Get statuses (optionally for a specific project)"""
        if project_key:
            return await self.client.get(
                JIRA_ENDPOINTS["project_statuses"],
                projectIdOrKey=project_key
            )
        else:
            return await self.client.get(JIRA_ENDPOINTS["statuses"])
    
    async def get_project_components(self, project_key: str) -> List[Dict]:
        """Get components for a project"""
        return await self.client.get(
            JIRA_ENDPOINTS["project_components"],
            projectIdOrKey=project_key
        )
    
    async def get_project_versions(self, project_key: str) -> List[Dict]:
        """Get versions for a project"""
        return await self.client.get(
            JIRA_ENDPOINTS["project_versions"],
            projectIdOrKey=project_key
        )
    
    async def search_users(self, query: str, max_results: int = 50) -> List[Dict]:
        """Search for users"""
        params = {
            "query": query,
            "maxResults": min(max_results, 1000)  # Jira limit
        }
        return await self.client.get(JIRA_ENDPOINTS["users_search"], params=params)
    
    async def get_current_user(self) -> Dict:
        """Get current authenticated user info"""
        return await self.client.get(JIRA_ENDPOINTS["myself"])
