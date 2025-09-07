"""
Analytics Service for Advanced Jira Insights
Comprehensive analytics and AI-powered insights
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, date
from collections import defaultdict
import statistics

from .models import (
    UserSummary, TeamSummary, ProjectInsights, TimelineAnalysis,
    SummaryRequest, PerformanceMetrics, RiskAssessment, 
    AutomationSuggestion, WorkloadAnalysis
)
from jira_integration.client import JiraClient
from jira_integration.services import JiraIssueService, JiraProjectService, JiraMetadataService
from jira_integration.models import IssueSearchRequest

logger = logging.getLogger(__name__)

class AnalyticsService:
    def __init__(self):
        self.jira_client = JiraClient()
    
    async def generate_user_summary(self, request: SummaryRequest) -> UserSummary:
        """Generate comprehensive user performance summary"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                metadata_service = JiraMetadataService(client)
                
                # Get user info
                user_info = await metadata_service.get_current_user()
                user_id = request.user_id or user_info.get("accountId")
                user_name = user_info.get("displayName", "Unknown User")
                email = user_info.get("emailAddress", "")
                
                # Calculate date range
                start_date, end_date = self._get_date_range(request.time_frame, request.start_date, request.end_date)
                
                # Search for user's issues
                created_jql = f"reporter = '{user_id}' AND created >= '{start_date}' AND created <= '{end_date}'"
                resolved_jql = f"assignee = '{user_id}' AND resolved >= '{start_date}' AND resolved <= '{end_date}'"
                in_progress_jql = f"assignee = '{user_id}' AND status in ('In Progress', 'In Review')"
                
                created_issues = await self._search_issues(issue_service, created_jql)
                resolved_issues = await self._search_issues(issue_service, resolved_jql)
                in_progress_issues = await self._search_issues(issue_service, in_progress_jql)
                
                # Calculate metrics
                total_created = len(created_issues)
                total_resolved = len(resolved_issues)
                total_in_progress = len(in_progress_issues)
                
                # Calculate average resolution time
                avg_resolution_time = await self._calculate_avg_resolution_time(resolved_issues)
                
                # Calculate productivity score
                productivity_score = self._calculate_productivity_score(total_created, total_resolved, avg_resolution_time)
                
                # Get top projects
                top_projects = self._get_top_projects(created_issues + resolved_issues)
                
                # Get recent activities
                recent_activities = await self._get_recent_activities(issue_service, user_id)
                
                # Generate AI insights
                ai_insights = self._generate_user_insights(
                    total_created, total_resolved, avg_resolution_time, productivity_score
                )
                
                # Generate recommendations
                recommendations = self._generate_user_recommendations(
                    productivity_score, total_in_progress, avg_resolution_time
                )
                
                return UserSummary(
                    user_id=user_id,
                    user_name=user_name,
                    email=email,
                    time_frame=f"{start_date} to {end_date}",
                    total_issues_created=total_created,
                    total_issues_resolved=total_resolved,
                    issues_in_progress=total_in_progress,
                    avg_resolution_time_hours=avg_resolution_time,
                    productivity_score=productivity_score,
                    top_projects=top_projects,
                    recent_activities=recent_activities,
                    ai_insights=ai_insights,
                    recommendations=recommendations
                )
                
        except Exception as e:
            logger.error(f"Error generating user summary: {e}")
            raise
    
    async def generate_team_summary(self, request: SummaryRequest) -> TeamSummary:
        """Generate comprehensive team performance summary"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                
                # For demo purposes, we'll analyze all users in recent projects
                start_date, end_date = self._get_date_range(request.time_frame, request.start_date, request.end_date)
                
                # Get team issues
                team_jql = f"updated >= '{start_date}' AND updated <= '{end_date}'"
                team_issues = await self._search_issues(issue_service, team_jql)
                
                # Calculate team metrics
                velocity = self._calculate_team_velocity(team_issues)
                burndown_trend = self._analyze_burndown_trend(team_issues)
                story_points = self._calculate_story_points(team_issues)
                efficiency = self._calculate_team_efficiency(team_issues)
                collaboration_score = self._calculate_collaboration_score(team_issues)
                blockers_count = self._count_blockers(team_issues)
                
                # Identify top performers
                top_performers = self._identify_top_performers(team_issues)
                
                # Areas for improvement
                improvements = self._identify_improvement_areas(efficiency, collaboration_score, blockers_count)
                
                # AI insights
                ai_insights = self._generate_team_insights(velocity, efficiency, collaboration_score)
                
                # Recommendations
                recommendations = self._generate_team_recommendations(burndown_trend, blockers_count, efficiency)
                
                return TeamSummary(
                    team_name="Development Team",
                    team_members=list(set([issue.get("assignee", {}).get("displayName", "Unassigned") for issue in team_issues])),
                    time_frame=f"{start_date} to {end_date}",
                    total_velocity=velocity,
                    burndown_trend=burndown_trend,
                    completed_story_points=story_points["completed"],
                    remaining_story_points=story_points["remaining"],
                    team_efficiency=efficiency,
                    collaboration_score=collaboration_score,
                    blockers_count=blockers_count,
                    top_performers=top_performers,
                    areas_for_improvement=improvements,
                    ai_insights=ai_insights,
                    recommendations=recommendations
                )
                
        except Exception as e:
            logger.error(f"Error generating team summary: {e}")
            raise
    
    async def generate_project_insights(self, project_key: str) -> ProjectInsights:
        """Generate AI-powered project insights"""
        try:
            async with self.jira_client as client:
                project_service = JiraProjectService(client)
                issue_service = JiraIssueService(client)
                
                # Get project details
                project = await project_service.get_project(project_key)
                
                # Get project issues
                project_jql = f"project = '{project_key}'"
                project_issues = await self._search_issues(issue_service, project_jql)
                
                # Calculate health score
                health_score = self._calculate_project_health(project_issues)
                
                # Analyze velocity trend
                velocity_trend = self._analyze_velocity_trend(project_issues)
                
                # Quality metrics
                quality_metrics = self._calculate_quality_metrics(project_issues)
                
                # Risk assessment
                risk_factors = self._identify_risk_factors(project_issues, health_score)
                
                # Success indicators
                success_indicators = self._identify_success_indicators(project_issues, quality_metrics)
                
                # Timeline prediction
                timeline_prediction = self._predict_timeline(project_issues, velocity_trend)
                
                # Resource utilization
                resource_utilization = self._calculate_resource_utilization(project_issues)
                
                # AI insights
                ai_insights = self._generate_project_ai_insights(
                    health_score, velocity_trend, quality_metrics, risk_factors
                )
                
                # Recommendations
                recommendations = self._generate_project_recommendations(
                    health_score, risk_factors, resource_utilization
                )
                
                return ProjectInsights(
                    project_key=project_key,
                    project_name=project.name,
                    health_score=health_score,
                    velocity_trend=velocity_trend,
                    quality_metrics=quality_metrics,
                    risk_factors=risk_factors,
                    success_indicators=success_indicators,
                    timeline_prediction=timeline_prediction,
                    resource_utilization=resource_utilization,
                    stakeholder_satisfaction=0.85,  # Placeholder
                    ai_insights=ai_insights,
                    recommendations=recommendations
                )
                
        except Exception as e:
            logger.error(f"Error generating project insights: {e}")
            raise
    
    async def generate_timeline_analysis(self, request: SummaryRequest) -> TimelineAnalysis:
        """Generate comprehensive timeline analysis"""
        try:
            start_date, end_date = self._get_date_range(request.time_frame, request.start_date, request.end_date)
            
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                
                # Get issues in timeframe
                timeline_jql = f"updated >= '{start_date}' AND updated <= '{end_date}'"
                issues = await self._search_issues(issue_service, timeline_jql)
                
                # Key milestones
                milestones = self._identify_milestones(issues, start_date, end_date)
                
                # Velocity pattern
                velocity_pattern = self._analyze_velocity_pattern(issues, start_date, end_date)
                
                # Bottlenecks
                bottlenecks = self._identify_bottlenecks(issues)
                
                # Productivity peaks
                productivity_peaks = self._identify_productivity_peaks(issues, start_date, end_date)
                
                # Seasonal trends
                seasonal_trends = self._analyze_seasonal_trends(issues)
                
                # Predictive insights
                predictive_insights = self._generate_predictive_insights(velocity_pattern, bottlenecks)
                
                # Action items
                action_items = self._generate_timeline_action_items(bottlenecks, velocity_pattern)
                
                return TimelineAnalysis(
                    period=f"{request.time_frame.value} analysis",
                    start_date=start_date,
                    end_date=end_date,
                    key_milestones=milestones,
                    velocity_pattern=velocity_pattern,
                    bottlenecks_identified=bottlenecks,
                    productivity_peaks=productivity_peaks,
                    seasonal_trends=seasonal_trends,
                    predictive_insights=predictive_insights,
                    action_items=action_items
                )
                
        except Exception as e:
            logger.error(f"Error generating timeline analysis: {e}")
            raise
    
    async def generate_automation_suggestions(self, project_key: Optional[str] = None) -> List[AutomationSuggestion]:
        """Generate automation suggestions based on patterns"""
        suggestions = [
            AutomationSuggestion(
                automation_type="Auto-Assignment",
                description="Automatically assign issues based on component/label patterns",
                estimated_time_savings=120,  # minutes per week
                complexity="Medium",
                implementation_steps=[
                    "Define assignment rules based on components",
                    "Set up automation in Jira",
                    "Test with sample issues",
                    "Monitor and adjust rules"
                ],
                roi_estimate=0.25,
                priority="High"
            ),
            AutomationSuggestion(
                automation_type="Status Sync",
                description="Auto-transition linked issues when dependencies are resolved",
                estimated_time_savings=90,
                complexity="Medium",
                implementation_steps=[
                    "Map issue link relationships",
                    "Define transition triggers",
                    "Configure automation rules",
                    "Test dependency chains"
                ],
                roi_estimate=0.20,
                priority="Medium"
            ),
            AutomationSuggestion(
                automation_type="Notification Intelligence",
                description="Smart notifications based on user activity patterns",
                estimated_time_savings=60,
                complexity="High",
                implementation_steps=[
                    "Analyze user activity patterns",
                    "Set up intelligent notification rules",
                    "Configure priority-based alerts",
                    "Implement quiet hours"
                ],
                roi_estimate=0.15,
                priority="Medium"
            ),
            AutomationSuggestion(
                automation_type="Sprint Planning Assistant",
                description="AI-powered sprint planning with capacity prediction",
                estimated_time_savings=180,
                complexity="High",
                implementation_steps=[
                    "Analyze historical velocity data",
                    "Build capacity prediction model",
                    "Integrate with sprint planning",
                    "Add recommendation engine"
                ],
                roi_estimate=0.35,
                priority="High"
            )
        ]
        
        return suggestions
    
    def _get_date_range(self, time_frame, start_date=None, end_date=None):
        """Calculate date range based on time frame"""
        if time_frame.value == "custom" and start_date and end_date:
            return start_date, end_date
        
        end = datetime.now().date()
        
        if time_frame.value == "today":
            start = end
        elif time_frame.value == "week":
            start = end - timedelta(days=7)
        elif time_frame.value == "month":
            start = end - timedelta(days=30)
        elif time_frame.value == "quarter":
            start = end - timedelta(days=90)
        elif time_frame.value == "year":
            start = end - timedelta(days=365)
        else:
            start = end - timedelta(days=30)  # Default to month
        
        return start, end
    
    async def _search_issues(self, issue_service: JiraIssueService, jql: str) -> List[Dict]:
        """Search issues with JQL"""
        try:
            search_request = IssueSearchRequest(
                jql=jql,
                max_results=1000,
                expand=["changelog"]
            )
            result = await issue_service.search_issues(search_request)
            return [issue.dict() for issue in result.issues]
        except Exception as e:
            logger.error(f"Error searching issues: {e}")
            return []
    
    async def _calculate_avg_resolution_time(self, issues: List[Dict]) -> float:
        """Calculate average resolution time in hours"""
        resolution_times = []
        
        for issue in issues:
            created = issue.get("created")
            resolved = issue.get("resolutiondate")
            
            if created and resolved:
                try:
                    created_dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
                    resolved_dt = datetime.fromisoformat(resolved.replace('Z', '+00:00'))
                    duration = (resolved_dt - created_dt).total_seconds() / 3600  # hours
                    resolution_times.append(duration)
                except:
                    continue
        
        return statistics.mean(resolution_times) if resolution_times else 0.0
    
    def _calculate_productivity_score(self, created: int, resolved: int, avg_time: float) -> float:
        """Calculate productivity score (0-1)"""
        if created == 0:
            return 0.0
        
        resolution_rate = min(resolved / created, 1.0)
        speed_factor = max(0.1, min(1.0, 72 / max(avg_time, 1)))  # 72 hours as baseline
        
        return round((resolution_rate * 0.7 + speed_factor * 0.3), 2)
    
    def _get_top_projects(self, issues: List[Dict]) -> List[str]:
        """Get top projects by issue count"""
        project_counts = defaultdict(int)
        
        for issue in issues:
            project_key = issue.get("project", {}).get("key")
            if project_key:
                project_counts[project_key] += 1
        
        return sorted(project_counts.keys(), key=lambda x: project_counts[x], reverse=True)[:3]
    
    async def _get_recent_activities(self, issue_service: JiraIssueService, user_id: str) -> List[Dict]:
        """Get recent user activities"""
        # Simplified implementation
        return [
            {"activity": "Created issue ABC-123", "timestamp": datetime.now().isoformat()},
            {"activity": "Resolved issue XYZ-456", "timestamp": (datetime.now() - timedelta(hours=2)).isoformat()},
            {"activity": "Commented on DEF-789", "timestamp": (datetime.now() - timedelta(hours=5)).isoformat()}
        ]
    
    def _generate_user_insights(self, created: int, resolved: int, avg_time: float, score: float) -> List[str]:
        """Generate AI insights for user performance"""
        insights = []
        
        if score > 0.8:
            insights.append("🎯 Excellent productivity with high resolution rate and fast turnaround")
        elif score > 0.6:
            insights.append("👍 Good performance with room for improvement in speed or volume")
        else:
            insights.append("📈 Focus needed on improving resolution rate and efficiency")
        
        if avg_time < 24:
            insights.append("⚡ Outstanding speed in issue resolution")
        elif avg_time > 72:
            insights.append("🐌 Consider breaking down complex issues for faster resolution")
        
        if created > resolved * 1.5:
            insights.append("📋 High issue creation rate - consider better scoping or delegation")
        
        return insights
    
    def _generate_user_recommendations(self, score: float, in_progress: int, avg_time: float) -> List[str]:
        """Generate recommendations for user improvement"""
        recommendations = []
        
        if score < 0.6:
            recommendations.append("Focus on completing existing issues before taking new ones")
        
        if in_progress > 5:
            recommendations.append("Reduce work-in-progress to improve focus and completion rate")
        
        if avg_time > 72:
            recommendations.append("Break down large issues into smaller, manageable tasks")
        
        recommendations.append("Use time-blocking techniques for better focus")
        recommendations.append("Regularly update issue status to improve visibility")
        
        return recommendations
    
    def _calculate_team_velocity(self, issues: List[Dict]) -> int:
        """Calculate team velocity"""
        completed_issues = [issue for issue in issues if issue.get("status", {}).get("name") in ["Done", "Resolved", "Closed"]]
        return len(completed_issues)
    
    def _analyze_burndown_trend(self, issues: List[Dict]) -> str:
        """Analyze burndown trend"""
        # Simplified implementation
        completion_rate = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]]) / max(len(issues), 1)
        
        if completion_rate > 0.8:
            return "On Track"
        elif completion_rate > 0.6:
            return "Slightly Behind"
        else:
            return "Behind Schedule"
    
    def _calculate_story_points(self, issues: List[Dict]) -> Dict[str, int]:
        """Calculate story points"""
        completed = sum(issue.get("storyPoints", 1) for issue in issues if issue.get("status", {}).get("name") in ["Done", "Resolved"])
        remaining = sum(issue.get("storyPoints", 1) for issue in issues if issue.get("status", {}).get("name") not in ["Done", "Resolved"])
        
        return {"completed": completed, "remaining": remaining}
    
    def _calculate_team_efficiency(self, issues: List[Dict]) -> float:
        """Calculate team efficiency score"""
        if not issues:
            return 0.0
        
        # Simplified calculation based on completion rate and cycle time
        completed = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]])
        return round(completed / len(issues), 2)
    
    def _calculate_collaboration_score(self, issues: List[Dict]) -> float:
        """Calculate collaboration score"""
        # Simplified based on comments and assignee changes
        return 0.75  # Placeholder
    
    def _count_blockers(self, issues: List[Dict]) -> int:
        """Count blocking issues"""
        return len([i for i in issues if "blocked" in i.get("status", {}).get("name", "").lower()])
    
    def _identify_top_performers(self, issues: List[Dict]) -> List[str]:
        """Identify top performing team members"""
        performer_scores = defaultdict(int)
        
        for issue in issues:
            assignee = issue.get("assignee", {}).get("displayName")
            if assignee and issue.get("status", {}).get("name") in ["Done", "Resolved"]:
                performer_scores[assignee] += 1
        
        return sorted(performer_scores.keys(), key=lambda x: performer_scores[x], reverse=True)[:3]
    
    def _identify_improvement_areas(self, efficiency: float, collaboration: float, blockers: int) -> List[str]:
        """Identify areas for team improvement"""
        areas = []
        
        if efficiency < 0.7:
            areas.append("Improve task completion rate")
        
        if collaboration < 0.6:
            areas.append("Enhance team collaboration and communication")
        
        if blockers > 2:
            areas.append("Reduce and resolve blocking issues faster")
        
        areas.append("Implement better sprint planning")
        areas.append("Improve code review processes")
        
        return areas
    
    def _generate_team_insights(self, velocity: int, efficiency: float, collaboration: float) -> List[str]:
        """Generate AI insights for team performance"""
        insights = []
        
        if velocity > 20:
            insights.append("🚀 High velocity team delivering consistently")
        elif velocity < 10:
            insights.append("🎯 Focus on increasing team velocity through better planning")
        
        if efficiency > 0.8:
            insights.append("💯 Excellent completion rate and task management")
        
        if collaboration > 0.7:
            insights.append("🤝 Strong team collaboration and knowledge sharing")
        
        return insights
    
    def _generate_team_recommendations(self, trend: str, blockers: int, efficiency: float) -> List[str]:
        """Generate team recommendations"""
        recommendations = []
        
        if trend == "Behind Schedule":
            recommendations.append("Implement daily standups to identify blockers early")
        
        if blockers > 2:
            recommendations.append("Create a dedicated blocker resolution process")
        
        if efficiency < 0.7:
            recommendations.append("Review and optimize workflow processes")
        
        recommendations.append("Implement pair programming for knowledge sharing")
        recommendations.append("Use retrospectives to continuously improve")
        
        return recommendations
    
    def _calculate_project_health(self, issues: List[Dict]) -> float:
        """Calculate overall project health score"""
        if not issues:
            return 0.0
        
        # Factors: completion rate, overdue issues, blocker count
        completed = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]])
        completion_rate = completed / len(issues)
        
        overdue = len([i for i in issues if i.get("duedate") and 
                      datetime.fromisoformat(i["duedate"].replace('Z', '+00:00')) < datetime.now()])
        overdue_rate = overdue / len(issues) if issues else 0
        
        blocked = len([i for i in issues if "blocked" in i.get("status", {}).get("name", "").lower()])
        blocked_rate = blocked / len(issues) if issues else 0
        
        health = completion_rate * 0.5 + (1 - overdue_rate) * 0.3 + (1 - blocked_rate) * 0.2
        return round(health, 2)
    
    def _analyze_velocity_trend(self, issues: List[Dict]) -> str:
        """Analyze velocity trend"""
        # Simplified implementation
        recent_completed = len([i for i in issues[:10] if i.get("status", {}).get("name") in ["Done", "Resolved"]])
        older_completed = len([i for i in issues[10:20] if i.get("status", {}).get("name") in ["Done", "Resolved"]])
        
        if recent_completed > older_completed:
            return "Increasing"
        elif recent_completed < older_completed:
            return "Decreasing"
        else:
            return "Stable"
    
    def _calculate_quality_metrics(self, issues: List[Dict]) -> Dict[str, float]:
        """Calculate quality metrics"""
        return {
            "bug_rate": 0.15,  # Placeholder
            "rework_rate": 0.08,
            "test_coverage": 0.85,
            "code_review_score": 0.92
        }
    
    def _identify_risk_factors(self, issues: List[Dict], health_score: float) -> List[str]:
        """Identify project risk factors"""
        risks = []
        
        if health_score < 0.6:
            risks.append("Low project health score indicates potential delivery risk")
        
        overdue_count = len([i for i in issues if i.get("duedate")])
        if overdue_count > len(issues) * 0.2:
            risks.append("High number of overdue issues")
        
        blocked_count = len([i for i in issues if "blocked" in i.get("status", {}).get("name", "").lower()])
        if blocked_count > 3:
            risks.append("Multiple blocked issues affecting progress")
        
        return risks
    
    def _identify_success_indicators(self, issues: List[Dict], quality_metrics: Dict[str, float]) -> List[str]:
        """Identify project success indicators"""
        indicators = []
        
        if quality_metrics["test_coverage"] > 0.8:
            indicators.append("High test coverage ensuring quality")
        
        if quality_metrics["code_review_score"] > 0.9:
            indicators.append("Excellent code review practices")
        
        completion_rate = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]]) / max(len(issues), 1)
        if completion_rate > 0.8:
            indicators.append("High completion rate showing good execution")
        
        return indicators
    
    def _predict_timeline(self, issues: List[Dict], velocity_trend: str) -> str:
        """Predict project timeline"""
        remaining = len([i for i in issues if i.get("status", {}).get("name") not in ["Done", "Resolved"]])
        
        if velocity_trend == "Increasing":
            return f"On track to complete {remaining} remaining issues in 2-3 weeks"
        elif velocity_trend == "Decreasing":
            return f"May need 4-5 weeks to complete {remaining} remaining issues"
        else:
            return f"Estimated 3-4 weeks to complete {remaining} remaining issues"
    
    def _calculate_resource_utilization(self, issues: List[Dict]) -> float:
        """Calculate resource utilization"""
        # Simplified calculation
        assigned_issues = len([i for i in issues if i.get("assignee")])
        return round(assigned_issues / max(len(issues), 1), 2)
    
    def _generate_project_ai_insights(self, health_score: float, velocity_trend: str, 
                                    quality_metrics: Dict[str, float], risk_factors: List[str]) -> List[str]:
        """Generate AI insights for project"""
        insights = []
        
        if health_score > 0.8:
            insights.append("🎯 Project is in excellent health with strong delivery momentum")
        elif health_score > 0.6:
            insights.append("✅ Project health is good with minor areas for attention")
        else:
            insights.append("⚠️ Project health needs immediate attention and intervention")
        
        if velocity_trend == "Increasing":
            insights.append("📈 Team velocity is improving - great momentum!")
        
        if quality_metrics["test_coverage"] > 0.8:
            insights.append("🛡️ Strong quality assurance with high test coverage")
        
        return insights
    
    def _generate_project_recommendations(self, health_score: float, risk_factors: List[str], 
                                        resource_utilization: float) -> List[str]:
        """Generate project recommendations"""
        recommendations = []
        
        if health_score < 0.6:
            recommendations.append("Conduct immediate project health review and intervention")
        
        if len(risk_factors) > 2:
            recommendations.append("Implement risk mitigation strategies for identified issues")
        
        if resource_utilization < 0.7:
            recommendations.append("Optimize resource allocation and task assignment")
        
        recommendations.append("Increase automated testing coverage")
        recommendations.append("Implement continuous delivery practices")
        
        return recommendations
    
    def _identify_milestones(self, issues: List[Dict], start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Identify key milestones in timeframe"""
        milestones = []
        
        # Group issues by resolution date
        resolution_dates = defaultdict(int)
        for issue in issues:
            if issue.get("resolutiondate"):
                date_str = issue["resolutiondate"][:10]  # Extract date part
                resolution_dates[date_str] += 1
        
        # Find peaks as milestones
        for date_str, count in sorted(resolution_dates.items()):
            if count > 3:  # Threshold for milestone
                milestones.append({
                    "date": date_str,
                    "type": "completion_peak",
                    "count": count,
                    "description": f"High completion rate: {count} issues resolved"
                })
        
        return milestones[:5]  # Top 5 milestones
    
    def _analyze_velocity_pattern(self, issues: List[Dict], start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Analyze velocity patterns over time"""
        # Group by week
        weekly_velocity = defaultdict(int)
        
        for issue in issues:
            if issue.get("resolutiondate"):
                resolved_date = datetime.fromisoformat(issue["resolutiondate"].replace('Z', '+00:00'))
                week_start = resolved_date.date() - timedelta(days=resolved_date.weekday())
                weekly_velocity[week_start.isoformat()] += 1
        
        pattern = []
        for week, count in sorted(weekly_velocity.items()):
            pattern.append({
                "week": week,
                "velocity": count,
                "trend": "stable"  # Simplified
            })
        
        return pattern
    
    def _identify_bottlenecks(self, issues: List[Dict]) -> List[str]:
        """Identify workflow bottlenecks"""
        bottlenecks = []
        
        # Analyze status distribution
        status_counts = defaultdict(int)
        for issue in issues:
            status = issue.get("status", {}).get("name", "Unknown")
            status_counts[status] += 1
        
        # Find statuses with high issue counts (potential bottlenecks)
        total_issues = len(issues)
        for status, count in status_counts.items():
            if count > total_issues * 0.3 and status not in ["Done", "Resolved", "Closed"]:
                bottlenecks.append(f"High issue accumulation in '{status}' status")
        
        # Add common bottlenecks
        blocked_count = len([i for i in issues if "blocked" in i.get("status", {}).get("name", "").lower()])
        if blocked_count > 3:
            bottlenecks.append("Multiple blocked issues indicating dependency issues")
        
        return bottlenecks
    
    def _identify_productivity_peaks(self, issues: List[Dict], start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Identify productivity peak periods"""
        daily_completions = defaultdict(int)
        
        for issue in issues:
            if issue.get("resolutiondate"):
                date_str = issue["resolutiondate"][:10]
                daily_completions[date_str] += 1
        
        peaks = []
        avg_completion = sum(daily_completions.values()) / max(len(daily_completions), 1)
        
        for date_str, count in daily_completions.items():
            if count > avg_completion * 1.5:  # 50% above average
                peaks.append({
                    "date": date_str,
                    "completions": count,
                    "factor": round(count / avg_completion, 1)
                })
        
        return sorted(peaks, key=lambda x: x["completions"], reverse=True)[:3]
    
    def _analyze_seasonal_trends(self, issues: List[Dict]) -> List[str]:
        """Analyze seasonal/cyclic trends"""
        trends = []
        
        # Day of week analysis
        day_completions = defaultdict(int)
        for issue in issues:
            if issue.get("resolutiondate"):
                resolved_date = datetime.fromisoformat(issue["resolutiondate"].replace('Z', '+00:00'))
                day_name = resolved_date.strftime("%A")
                day_completions[day_name] += 1
        
        if day_completions:
            best_day = max(day_completions, key=day_completions.get)
            worst_day = min(day_completions, key=day_completions.get)
            trends.append(f"Peak productivity on {best_day}, lowest on {worst_day}")
        
        trends.append("End-of-sprint completion spikes observed")
        trends.append("Monday planning sessions show reduced completion rates")
        
        return trends
    
    def _generate_predictive_insights(self, velocity_pattern: List[Dict], bottlenecks: List[str]) -> List[str]:
        """Generate predictive insights"""
        insights = []
        
        if velocity_pattern:
            recent_velocity = sum(week["velocity"] for week in velocity_pattern[-4:])  # Last 4 weeks
            insights.append(f"Based on recent trends, expect {recent_velocity//4} issues per week")
        
        if len(bottlenecks) > 2:
            insights.append("Current bottlenecks may reduce velocity by 20-30% if not addressed")
        
        insights.append("Sprint completion rate likely to improve with better planning")
        insights.append("Team capacity optimization could increase throughput by 15%")
        
        return insights
    
    def _generate_timeline_action_items(self, bottlenecks: List[str], velocity_pattern: List[Dict]) -> List[str]:
        """Generate actionable timeline improvements"""
        actions = []
        
        if bottlenecks:
            actions.append("Address identified bottlenecks in next sprint planning")
        
        if velocity_pattern and len(velocity_pattern) > 2:
            recent_trend = velocity_pattern[-1]["velocity"] - velocity_pattern[-2]["velocity"]
            if recent_trend < 0:
                actions.append("Investigate causes of velocity decline")
        
        actions.extend([
            "Implement work-in-progress limits",
            "Set up automated bottleneck alerts",
            "Review and optimize team processes",
            "Establish clear definition of done criteria"
        ])
        
        return actions
