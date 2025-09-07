"""
AI Features Router
FastAPI router for AI-powered Jira features
"""
import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query, Request
from datetime import date

from .models import (
    ChatMessage, ChatResponse, SummaryRequest, UserSummary, 
    TeamSummary, ProjectInsights, TimelineAnalysis, AutomationSuggestion,
    PerformanceMetrics, RiskAssessment, WorkloadAnalysis, SmartNotification
)
from .chat_service import ChatService
from .analytics_service import AnalyticsService
from .automation_service import AutomationService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Features"])

# Dependency to get chat service
async def get_chat_service(request: Request) -> ChatService:
    """Get chat service from app state"""
    return request.app.state.chat_service

# Analytics service dependency
async def get_analytics_service() -> AnalyticsService:
    """Get analytics service"""
    return AnalyticsService()

# Automation service dependency
async def get_automation_service() -> AutomationService:
    """Get automation service"""
    return AutomationService()

# Chat Endpoints
@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(
    message: ChatMessage,
    chat_service: ChatService = Depends(get_chat_service)
):
    """Chat with AI assistant for Jira management"""
    try:
        response = await chat_service.chat(message)
        return response
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/history/{user_id}")
async def get_chat_history(
    user_id: str,
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get chat history for a user"""
    try:
        history = await chat_service.get_conversation_history(user_id)
        return {"history": history}
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/chat/history/{user_id}")
async def clear_chat_history(
    user_id: str,
    chat_service: ChatService = Depends(get_chat_service)
):
    """Clear chat history for a user"""
    try:
        await chat_service.clear_conversation(user_id)
        return {"message": "Chat history cleared successfully"}
    except Exception as e:
        logger.error(f"Error clearing chat history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics Endpoints
@router.post("/analytics/user-summary", response_model=UserSummary)
async def get_user_summary(
    request: SummaryRequest,
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """Generate comprehensive user performance summary"""
    try:
        summary = await analytics_service.generate_user_summary(request)
        return summary
    except Exception as e:
        logger.error(f"Error generating user summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/team-summary", response_model=TeamSummary)
async def get_team_summary(
    request: SummaryRequest,
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """Generate comprehensive team performance summary"""
    try:
        summary = await analytics_service.generate_team_summary(request)
        return summary
    except Exception as e:
        logger.error(f"Error generating team summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/project-insights/{project_key}", response_model=ProjectInsights)
async def get_project_insights(
    project_key: str,
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """Generate AI-powered project insights"""
    try:
        insights = await analytics_service.generate_project_insights(project_key)
        return insights
    except Exception as e:
        logger.error(f"Error generating project insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/timeline-analysis", response_model=TimelineAnalysis)
async def get_timeline_analysis(
    request: SummaryRequest,
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """Generate comprehensive timeline analysis"""
    try:
        analysis = await analytics_service.generate_timeline_analysis(request)
        return analysis
    except Exception as e:
        logger.error(f"Error generating timeline analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/automation-suggestions", response_model=List[AutomationSuggestion])
async def get_automation_suggestions(
    project_key: Optional[str] = Query(None, description="Project key for specific suggestions"),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """Get automation suggestions based on patterns"""
    try:
        suggestions = await analytics_service.generate_automation_suggestions(project_key)
        return suggestions
    except Exception as e:
        logger.error(f"Error generating automation suggestions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Advanced Analytics Endpoints
@router.get("/analytics/performance-metrics")
async def get_performance_metrics(
    user_id: Optional[str] = Query(None, description="User ID for individual metrics"),
    team_id: Optional[str] = Query(None, description="Team ID for team metrics"),
    project_key: Optional[str] = Query(None, description="Project key for project metrics"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get detailed performance metrics"""
    try:
        metrics = await automation_service.get_performance_metrics(user_id, team_id, project_key)
        return metrics
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/risk-assessment/{project_key}", response_model=RiskAssessment)
async def get_risk_assessment(
    project_key: str,
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get AI-powered risk assessment for project"""
    try:
        assessment = await automation_service.assess_project_risks(project_key)
        return assessment
    except Exception as e:
        logger.error(f"Error generating risk assessment: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/workload-analysis/{user_id}", response_model=WorkloadAnalysis)
async def get_workload_analysis(
    user_id: str,
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get workload analysis for user"""
    try:
        analysis = await automation_service.analyze_user_workload(user_id)
        return analysis
    except Exception as e:
        logger.error(f"Error analyzing workload: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/notifications/smart", response_model=List[SmartNotification])
async def get_smart_notifications(
    user_id: Optional[str] = Query(None, description="User ID for personalized notifications"),
    priority: Optional[str] = Query(None, description="Filter by priority: low, medium, high"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get AI-powered smart notifications"""
    try:
        notifications = await automation_service.generate_smart_notifications(user_id, priority)
        return notifications
    except Exception as e:
        logger.error(f"Error generating smart notifications: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Predictive Analytics
@router.get("/predictions/sprint-completion/{project_key}")
async def predict_sprint_completion(
    project_key: str,
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Predict sprint completion based on current velocity"""
    try:
        prediction = await automation_service.predict_sprint_completion(project_key)
        return prediction
    except Exception as e:
        logger.error(f"Error predicting sprint completion: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predictions/resource-needs/{project_key}")
async def predict_resource_needs(
    project_key: str,
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Predict future resource needs for project"""
    try:
        prediction = await automation_service.predict_resource_needs(project_key)
        return prediction
    except Exception as e:
        logger.error(f"Error predicting resource needs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predictions/delivery-timeline/{project_key}")
async def predict_delivery_timeline(
    project_key: str,
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Predict project delivery timeline"""
    try:
        prediction = await automation_service.predict_delivery_timeline(project_key)
        return prediction
    except Exception as e:
        logger.error(f"Error predicting delivery timeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# AI-Powered Recommendations
@router.get("/recommendations/process-improvements/{project_key}")
async def get_process_improvements(
    project_key: str,
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get AI-powered process improvement recommendations"""
    try:
        recommendations = await automation_service.suggest_process_improvements(project_key)
        return recommendations
    except Exception as e:
        logger.error(f"Error getting process improvements: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendations/team-optimization")
async def get_team_optimization(
    team_id: Optional[str] = Query(None, description="Team ID"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get team optimization recommendations"""
    try:
        recommendations = await automation_service.optimize_team_performance(team_id)
        return recommendations
    except Exception as e:
        logger.error(f"Error getting team optimization: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendations/capacity-planning")
async def get_capacity_planning(
    project_key: Optional[str] = Query(None, description="Project key"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get AI-powered capacity planning recommendations"""
    try:
        planning = await automation_service.plan_capacity(project_key)
        return planning
    except Exception as e:
        logger.error(f"Error getting capacity planning: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Real-time Intelligence
@router.get("/intelligence/daily-digest")
async def get_daily_digest(
    user_id: Optional[str] = Query(None, description="User ID for personalized digest"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Get AI-generated daily digest"""
    try:
        digest = await automation_service.generate_daily_digest(user_id)
        return digest
    except Exception as e:
        logger.error(f"Error generating daily digest: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/intelligence/anomaly-detection")
async def detect_anomalies(
    project_key: Optional[str] = Query(None, description="Project key"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Detect anomalies in project or team performance"""
    try:
        anomalies = await automation_service.detect_anomalies(project_key)
        return anomalies
    except Exception as e:
        logger.error(f"Error detecting anomalies: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/intelligence/trend-analysis")
async def analyze_trends(
    scope: str = Query("project", description="Analysis scope: project, team, user"),
    identifier: Optional[str] = Query(None, description="Project key, team ID, or user ID"),
    automation_service: AutomationService = Depends(get_automation_service)
):
    """Analyze trends across different scopes"""
    try:
        trends = await automation_service.analyze_trends(scope, identifier)
        return trends
    except Exception as e:
        logger.error(f"Error analyzing trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))
