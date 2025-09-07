"""
AI Models for Enhanced Jira Features
Pydantic models for AI-powered functionality
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel
from enum import Enum

class SummaryType(str, Enum):
    USER = "user"
    TEAM = "team"
    PROJECT = "project"
    SPRINT = "sprint"
    TIMELINE = "timeline"
    PERFORMANCE = "performance"

class TimeFrame(str, Enum):
    TODAY = "today"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
    CUSTOM = "custom"

class ChatMessage(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None
    user_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    suggested_actions: List[str] = []
    jira_data: Optional[Dict[str, Any]] = None
    confidence: float = 0.0

class SummaryRequest(BaseModel):
    summary_type: SummaryType
    time_frame: TimeFrame
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    user_id: Optional[str] = None
    project_key: Optional[str] = None
    team_ids: Optional[List[str]] = None
    include_metrics: bool = True
    include_insights: bool = True

class UserSummary(BaseModel):
    user_id: str
    user_name: str
    email: str
    time_frame: str
    total_issues_created: int
    total_issues_resolved: int
    issues_in_progress: int
    avg_resolution_time_hours: float
    productivity_score: float
    top_projects: List[str]
    recent_activities: List[Dict[str, Any]]
    ai_insights: List[str]
    recommendations: List[str]

class TeamSummary(BaseModel):
    team_name: str
    team_members: List[str]
    time_frame: str
    total_velocity: int
    burndown_trend: str
    completed_story_points: int
    remaining_story_points: int
    team_efficiency: float
    collaboration_score: float
    blockers_count: int
    top_performers: List[str]
    areas_for_improvement: List[str]
    ai_insights: List[str]
    recommendations: List[str]

class ProjectInsights(BaseModel):
    project_key: str
    project_name: str
    health_score: float
    velocity_trend: str
    quality_metrics: Dict[str, float]
    risk_factors: List[str]
    success_indicators: List[str]
    timeline_prediction: str
    resource_utilization: float
    stakeholder_satisfaction: float
    ai_insights: List[str]
    recommendations: List[str]

class TimelineAnalysis(BaseModel):
    period: str
    start_date: date
    end_date: date
    key_milestones: List[Dict[str, Any]]
    velocity_pattern: List[Dict[str, Any]]
    bottlenecks_identified: List[str]
    productivity_peaks: List[Dict[str, Any]]
    seasonal_trends: List[str]
    predictive_insights: List[str]
    action_items: List[str]

class AutomationSuggestion(BaseModel):
    automation_type: str
    description: str
    estimated_time_savings: int
    complexity: str
    implementation_steps: List[str]
    roi_estimate: float
    priority: str

class PerformanceMetrics(BaseModel):
    user_id: Optional[str] = None
    team_id: Optional[str] = None
    project_key: Optional[str] = None
    cycle_time_avg: float
    lead_time_avg: float
    throughput: int
    quality_score: float
    collaboration_index: float
    innovation_score: float
    satisfaction_rating: float
    trend_direction: str
    benchmarks: Dict[str, float]

class RiskAssessment(BaseModel):
    risk_level: str
    risk_factors: List[Dict[str, Any]]
    mitigation_strategies: List[str]
    probability: float
    impact: float
    timeline_affected: str
    recommended_actions: List[str]

class SmartNotification(BaseModel):
    notification_type: str
    priority: str
    title: str
    message: str
    action_required: bool
    suggested_actions: List[str]
    deadline: Optional[datetime] = None
    related_issues: List[str] = []

class WorkloadAnalysis(BaseModel):
    user_id: str
    current_capacity: float
    optimal_capacity: float
    overload_risk: float
    task_distribution: Dict[str, int]
    stress_indicators: List[str]
    balancing_suggestions: List[str]
    reallocation_options: List[Dict[str, Any]]
