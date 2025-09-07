"""
Jira Data Models
Pydantic models for Jira API requests and responses
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field

# Base Models
class JiraUser(BaseModel):
    accountId: str
    displayName: str
    emailAddress: Optional[str] = None
    active: bool = True
    avatarUrls: Optional[Dict[str, str]] = None

class JiraProject(BaseModel):
    id: str
    key: str
    name: str
    description: Optional[str] = None
    projectTypeKey: str
    simplified: bool = False
    style: str = "classic"
    avatarUrls: Optional[Dict[str, str]] = None
    lead: Optional[JiraUser] = None

class JiraIssueType(BaseModel):
    id: str
    name: str
    description: str
    iconUrl: Optional[str] = None
    subtask: bool = False

class JiraStatus(BaseModel):
    id: str
    name: str
    description: str
    iconUrl: Optional[str] = None
    statusCategory: Optional[Dict[str, Any]] = None

class JiraPriority(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    iconUrl: Optional[str] = None

class JiraComponent(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    lead: Optional[JiraUser] = None
    project: Optional[str] = None

class JiraVersion(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    archived: bool = False
    released: bool = False
    releaseDate: Optional[str] = None

# Issue Models
class JiraIssueFields(BaseModel):
    summary: str
    description: Optional[Any] = None  # Can be ADF format or string
    issuetype: JiraIssueType
    project: JiraProject
    assignee: Optional[JiraUser] = None
    reporter: Optional[JiraUser] = None
    priority: Optional[JiraPriority] = None
    status: Optional[JiraStatus] = None
    components: Optional[List[JiraComponent]] = []
    fixVersions: Optional[List[JiraVersion]] = []
    labels: Optional[List[str]] = []
    duedate: Optional[str] = None
    # Custom fields can be added dynamically
    
    class Config:
        extra = "allow"  # Allow additional fields for custom fields

class JiraIssue(BaseModel):
    id: str
    key: str
    self: str
    fields: JiraIssueFields
    expand: Optional[str] = None

class JiraComment(BaseModel):
    id: str
    body: Any  # ADF format or string
    author: JiraUser
    created: str
    updated: str

class JiraWorklog(BaseModel):
    id: str
    comment: Optional[Any] = None
    timeSpent: str
    timeSpentSeconds: int
    author: JiraUser
    created: str
    updated: str
    started: str

# Request Models
class CreateProjectRequest(BaseModel):
    key: str = Field(..., min_length=2, max_length=10, description="Project key (2-10 characters)")
    name: str = Field(..., min_length=1, max_length=80, description="Project name")
    description: Optional[str] = Field(None, max_length=255, description="Project description")
    projectTypeKey: str = Field("software", description="Project type (software, business, service_desk)")
    projectTemplateKey: Optional[str] = None
    leadAccountId: str = Field(..., description="Account ID of project lead")
    assigneeType: str = Field("PROJECT_LEAD", description="Default assignee type")
    avatarId: Optional[int] = None
    categoryId: Optional[int] = None
    issueSecurityScheme: Optional[int] = None
    permissionScheme: Optional[int] = None
    notificationScheme: Optional[int] = None
    url: Optional[str] = None

class UpdateProjectRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=80)
    description: Optional[str] = Field(None, max_length=255)
    leadAccountId: Optional[str] = None
    assigneeType: Optional[str] = None
    avatarId: Optional[int] = None
    categoryId: Optional[int] = None
    url: Optional[str] = None

class CreateIssueRequest(BaseModel):
    summary: str = Field(..., min_length=1, max_length=255, description="Issue summary")
    description: Optional[Union[str, Dict]] = None
    projectKey: str = Field(..., description="Project key where issue will be created")
    issueTypeId: str = Field(..., description="Issue type ID")
    assigneeAccountId: Optional[str] = None
    reporterAccountId: Optional[str] = None
    priorityId: Optional[str] = None
    components: Optional[List[str]] = []  # Component IDs
    fixVersions: Optional[List[str]] = []  # Version IDs
    labels: Optional[List[str]] = []
    duedate: Optional[str] = None  # YYYY-MM-DD format
    parentKey: Optional[str] = None  # For subtasks
    customFields: Optional[Dict[str, Any]] = {}  # Custom field values

class UpdateIssueRequest(BaseModel):
    summary: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[Union[str, Dict]] = None
    assigneeAccountId: Optional[str] = None
    priorityId: Optional[str] = None
    components: Optional[List[str]] = None
    fixVersions: Optional[List[str]] = None
    labels: Optional[List[str]] = None
    duedate: Optional[str] = None
    customFields: Optional[Dict[str, Any]] = None

class TransitionIssueRequest(BaseModel):
    transitionId: str = Field(..., description="ID of the transition to perform")
    fields: Optional[Dict[str, Any]] = {}  # Fields to update during transition
    comment: Optional[str] = None

class IssueSearchRequest(BaseModel):
    jql: Optional[str] = Field(None, description="JQL query string")
    projectKeys: Optional[List[str]] = []
    issueTypes: Optional[List[str]] = []
    statuses: Optional[List[str]] = []
    assignees: Optional[List[str]] = []
    labels: Optional[List[str]] = []
    components: Optional[List[str]] = []
    fixVersions: Optional[List[str]] = []
    createdAfter: Optional[str] = None  # ISO format
    createdBefore: Optional[str] = None
    updatedAfter: Optional[str] = None
    updatedBefore: Optional[str] = None
    orderBy: Optional[str] = "created DESC"
    maxResults: Optional[int] = Field(50, le=100, description="Maximum results per page")
    startAt: Optional[int] = Field(0, ge=0, description="Starting index for pagination")
    expand: Optional[List[str]] = ["names", "schema", "operations"]

class AddCommentRequest(BaseModel):
    body: Union[str, Dict] = Field(..., description="Comment content (string or ADF)")
    visibility: Optional[Dict[str, str]] = None  # For restricted comments

class AddWorklogRequest(BaseModel):
    timeSpent: str = Field(..., description="Time spent (e.g., '1h 30m', '2d')")
    comment: Optional[Union[str, Dict]] = None
    started: Optional[str] = None  # ISO datetime
    visibility: Optional[Dict[str, str]] = None

# Response Models
class ProjectCreatedResponse(BaseModel):
    id: str
    key: str
    self: str

class IssueCreatedResponse(BaseModel):
    id: str
    key: str
    self: str

class IssueSearchResponse(BaseModel):
    expand: Optional[str] = None
    startAt: int
    maxResults: int
    total: int
    issues: List[JiraIssue]

class TransitionInfo(BaseModel):
    id: str
    name: str
    to: JiraStatus
    hasScreen: bool = False
    isGlobal: bool = False
    isInitial: bool = False
    isConditional: bool = False

class IssueTransitionsResponse(BaseModel):
    expand: str
    transitions: List[TransitionInfo]

class ConnectionTestResponse(BaseModel):
    status: str
    user: Optional[str] = None
    email: Optional[str] = None
    error: Optional[str] = None
    status_code: Optional[int] = None

# Utility Models
class PaginationParams(BaseModel):
    startAt: int = Field(0, ge=0)
    maxResults: int = Field(50, ge=1, le=100)

class JiraErrorResponse(BaseModel):
    errorMessages: List[str] = []
    errors: Dict[str, str] = {}
    status: Optional[int] = None
