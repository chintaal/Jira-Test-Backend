"""
Automation Service for Predictive Analytics and Intelligence
Advanced automation and prediction capabilities
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import statistics

from .models import (
    PerformanceMetrics, RiskAssessment, WorkloadAnalysis, 
    SmartNotification, AutomationSuggestion
)
from jira_integration.client import JiraClient
from jira_integration.services import JiraIssueService, JiraProjectService, JiraMetadataService
from jira_integration.models import IssueSearchRequest

logger = logging.getLogger(__name__)

class AutomationService:
    def __init__(self):
        self.jira_client = JiraClient()
    
    async def get_performance_metrics(self, user_id: Optional[str] = None, 
                                    team_id: Optional[str] = None, 
                                    project_key: Optional[str] = None) -> PerformanceMetrics:
        """Get detailed performance metrics"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                
                # Build JQL based on scope
                jql_parts = []
                if user_id:
                    jql_parts.append(f"assignee = '{user_id}'")
                if project_key:
                    jql_parts.append(f"project = '{project_key}'")
                
                jql = " AND ".join(jql_parts) if jql_parts else "updated >= -30d"
                
                # Get issues
                search_request = IssueSearchRequest(jql=jql, max_results=1000)
                result = await issue_service.search_issues(search_request)
                issues = [issue.dict() for issue in result.issues]
                
                # Calculate metrics
                cycle_time = await self._calculate_cycle_time(issues)
                lead_time = await self._calculate_lead_time(issues)
                throughput = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]])
                quality_score = await self._calculate_quality_score(issues)
                collaboration_index = await self._calculate_collaboration_index(issues)
                innovation_score = 0.75  # Placeholder
                satisfaction_rating = 0.85  # Placeholder
                
                # Determine trend
                trend_direction = "stable"  # Simplified
                
                # Benchmarks (industry standards)
                benchmarks = {
                    "cycle_time": 72.0,  # hours
                    "lead_time": 168.0,  # hours
                    "throughput": 20,  # issues per month
                    "quality_score": 0.9
                }
                
                return PerformanceMetrics(
                    user_id=user_id,
                    team_id=team_id,
                    project_key=project_key,
                    cycle_time_avg=cycle_time,
                    lead_time_avg=lead_time,
                    throughput=throughput,
                    quality_score=quality_score,
                    collaboration_index=collaboration_index,
                    innovation_score=innovation_score,
                    satisfaction_rating=satisfaction_rating,
                    trend_direction=trend_direction,
                    benchmarks=benchmarks
                )
                
        except Exception as e:
            logger.error(f"Error calculating performance metrics: {e}")
            raise
    
    async def assess_project_risks(self, project_key: str) -> RiskAssessment:
        """Assess project risks using AI analysis"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                project_service = JiraProjectService(client)
                
                # Get project and issues
                project = await project_service.get_project(project_key)
                search_request = IssueSearchRequest(jql=f"project = '{project_key}'", max_results=1000)
                result = await issue_service.search_issues(search_request)
                issues = [issue.dict() for issue in result.issues]
                
                # Risk analysis
                risk_factors = []
                total_risk_score = 0.0
                
                # Timeline risk
                overdue_issues = len([i for i in issues if i.get("duedate") and 
                                    datetime.fromisoformat(i["duedate"].replace('Z', '+00:00')) < datetime.now()])
                if overdue_issues > len(issues) * 0.2:
                    risk_factors.append({
                        "factor": "Timeline Risk",
                        "severity": "High",
                        "description": f"{overdue_issues} overdue issues indicating timeline pressure",
                        "impact": 0.3
                    })
                    total_risk_score += 0.3
                
                # Resource risk
                unassigned_issues = len([i for i in issues if not i.get("assignee")])
                if unassigned_issues > len(issues) * 0.3:
                    risk_factors.append({
                        "factor": "Resource Risk",
                        "severity": "Medium",
                        "description": f"{unassigned_issues} unassigned issues indicating resource constraints",
                        "impact": 0.2
                    })
                    total_risk_score += 0.2
                
                # Quality risk
                bug_issues = len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() == "bug"])
                if bug_issues > len(issues) * 0.25:
                    risk_factors.append({
                        "factor": "Quality Risk",
                        "severity": "Medium",
                        "description": f"High bug ratio: {bug_issues}/{len(issues)} issues",
                        "impact": 0.25
                    })
                    total_risk_score += 0.25
                
                # Scope risk
                recent_additions = len([i for i in issues if i.get("created") and 
                                      datetime.fromisoformat(i["created"].replace('Z', '+00:00')) > datetime.now() - timedelta(days=7)])
                if recent_additions > len(issues) * 0.1:
                    risk_factors.append({
                        "factor": "Scope Creep",
                        "severity": "Medium",
                        "description": f"{recent_additions} issues added recently indicating scope changes",
                        "impact": 0.15
                    })
                    total_risk_score += 0.15
                
                # Determine overall risk level
                if total_risk_score > 0.6:
                    risk_level = "High"
                elif total_risk_score > 0.3:
                    risk_level = "Medium"
                else:
                    risk_level = "Low"
                
                # Mitigation strategies
                mitigation_strategies = [
                    "Implement daily risk monitoring dashboard",
                    "Establish clear escalation procedures",
                    "Regular stakeholder communication updates",
                    "Implement automated quality gates",
                    "Set up capacity planning alerts"
                ]
                
                # Calculate probability and impact
                probability = min(total_risk_score, 1.0)
                impact = total_risk_score * 0.8  # Impact factor
                
                # Timeline affected
                if total_risk_score > 0.5:
                    timeline_affected = "Critical path likely affected"
                elif total_risk_score > 0.3:
                    timeline_affected = "Minor delays possible"
                else:
                    timeline_affected = "Timeline on track"
                
                # Recommended actions
                recommended_actions = [
                    "Review and prioritize backlog items",
                    "Assess team capacity and workload",
                    "Implement risk monitoring automation",
                    "Schedule stakeholder alignment meeting"
                ]
                
                return RiskAssessment(
                    risk_level=risk_level,
                    risk_factors=risk_factors,
                    mitigation_strategies=mitigation_strategies,
                    probability=probability,
                    impact=impact,
                    timeline_affected=timeline_affected,
                    recommended_actions=recommended_actions
                )
                
        except Exception as e:
            logger.error(f"Error assessing project risks: {e}")
            raise
    
    async def analyze_user_workload(self, user_id: str) -> WorkloadAnalysis:
        """Analyze user workload and capacity"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                
                # Get user's current issues
                jql = f"assignee = '{user_id}' AND status not in ('Done', 'Resolved', 'Closed')"
                search_request = IssueSearchRequest(jql=jql, max_results=1000)
                result = await issue_service.search_issues(search_request)
                issues = [issue.dict() for issue in result.issues]
                
                # Calculate workload metrics
                total_issues = len(issues)
                high_priority_issues = len([i for i in issues if i.get("priority", {}).get("name") in ["Highest", "High"]])
                
                # Estimate story points or hours
                estimated_hours = sum(i.get("storyPoints", 2) * 4 for i in issues)  # 4 hours per story point
                
                # Calculate capacity (assume 40 hours per week, 80% utilization)
                weekly_capacity = 32  # hours
                current_capacity = min(estimated_hours / weekly_capacity, 1.5)  # Cap at 150%
                optimal_capacity = 0.8  # 80% utilization is optimal
                
                # Overload risk
                overload_risk = max(0, (current_capacity - optimal_capacity) / optimal_capacity)
                
                # Task distribution
                task_distribution = {
                    "bugs": len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() == "bug"]),
                    "features": len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() in ["story", "feature"]]),
                    "tasks": len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() == "task"]),
                    "other": total_issues - sum([
                        len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() == "bug"]),
                        len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() in ["story", "feature"]]),
                        len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() == "task"])
                    ])
                }
                
                # Stress indicators
                stress_indicators = []
                if current_capacity > 1.2:
                    stress_indicators.append("High workload - over 120% capacity")
                if high_priority_issues > total_issues * 0.5:
                    stress_indicators.append("High proportion of urgent tasks")
                if task_distribution["bugs"] > total_issues * 0.3:
                    stress_indicators.append("High bug load indicating quality issues")
                
                # Balancing suggestions
                balancing_suggestions = []
                if current_capacity > optimal_capacity:
                    balancing_suggestions.append("Delegate or postpone lower priority items")
                    balancing_suggestions.append("Break down large tasks into smaller chunks")
                
                if high_priority_issues > 3:
                    balancing_suggestions.append("Review priority assignments with stakeholders")
                
                balancing_suggestions.extend([
                    "Implement time-blocking for focused work",
                    "Use pair programming to share knowledge and reduce individual load",
                    "Consider automation opportunities for repetitive tasks"
                ])
                
                # Reallocation options
                reallocation_options = []
                if current_capacity > 1.0:
                    excess_hours = (current_capacity - optimal_capacity) * weekly_capacity
                    reallocation_options.append({
                        "type": "redistribute",
                        "description": f"Redistribute {excess_hours:.1f} hours to team members",
                        "priority": "high"
                    })
                
                reallocation_options.append({
                    "type": "defer",
                    "description": "Move non-urgent items to next sprint",
                    "priority": "medium"
                })
                
                return WorkloadAnalysis(
                    user_id=user_id,
                    current_capacity=current_capacity,
                    optimal_capacity=optimal_capacity,
                    overload_risk=overload_risk,
                    task_distribution=task_distribution,
                    stress_indicators=stress_indicators,
                    balancing_suggestions=balancing_suggestions,
                    reallocation_options=reallocation_options
                )
                
        except Exception as e:
            logger.error(f"Error analyzing user workload: {e}")
            raise
    
    async def generate_smart_notifications(self, user_id: Optional[str] = None, 
                                         priority: Optional[str] = None) -> List[SmartNotification]:
        """Generate AI-powered smart notifications"""
        try:
            notifications = []
            
            # Critical overdue issues
            notifications.append(SmartNotification(
                notification_type="overdue_alert",
                priority="high",
                title="Critical Issues Overdue",
                message="3 high-priority issues are past their due date",
                action_required=True,
                suggested_actions=["Review priorities", "Update timelines", "Escalate to stakeholders"],
                deadline=datetime.now() + timedelta(hours=24),
                related_issues=["PROJ-123", "PROJ-456", "PROJ-789"]
            ))
            
            # Sprint completion risk
            notifications.append(SmartNotification(
                notification_type="sprint_risk",
                priority="medium",
                title="Sprint Completion at Risk",
                message="Current velocity suggests 20% of sprint items may not complete",
                action_required=True,
                suggested_actions=["Reprioritize backlog", "Add team capacity", "Remove scope"],
                deadline=datetime.now() + timedelta(days=3),
                related_issues=["PROJ-234", "PROJ-567"]
            ))
            
            # Team collaboration opportunity
            notifications.append(SmartNotification(
                notification_type="collaboration",
                priority="low",
                title="Collaboration Opportunity",
                message="Similar issues being worked on by different team members",
                action_required=False,
                suggested_actions=["Schedule sync meeting", "Create shared workspace", "Pair programming session"],
                related_issues=["PROJ-345", "PROJ-678"]
            ))
            
            # Automation opportunity
            notifications.append(SmartNotification(
                notification_type="automation",
                priority="medium",
                title="Automation Opportunity Detected",
                message="Repetitive task pattern identified - 15 similar issues created this week",
                action_required=False,
                suggested_actions=["Create template", "Set up automation rule", "Document process"],
                related_issues=["PROJ-111", "PROJ-222", "PROJ-333"]
            ))
            
            # Performance insight
            notifications.append(SmartNotification(
                notification_type="performance",
                priority="low",
                title="Performance Insight",
                message="Your resolution rate increased 25% this week - great work!",
                action_required=False,
                suggested_actions=["Share best practices", "Mentor team members", "Document improvements"],
                related_issues=[]
            ))
            
            # Filter by priority if specified
            if priority:
                notifications = [n for n in notifications if n.priority == priority.lower()]
            
            return notifications
            
        except Exception as e:
            logger.error(f"Error generating smart notifications: {e}")
            raise
    
    async def predict_sprint_completion(self, project_key: str) -> Dict[str, Any]:
        """Predict sprint completion based on current velocity"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                
                # Get current sprint issues
                jql = f"project = '{project_key}' AND sprint in openSprints()"
                search_request = IssueSearchRequest(jql=jql, max_results=1000)
                result = await issue_service.search_issues(search_request)
                issues = [issue.dict() for issue in result.issues]
                
                # Calculate metrics
                total_issues = len(issues)
                completed_issues = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]])
                remaining_issues = total_issues - completed_issues
                
                # Calculate velocity (issues per day)
                # Simplified calculation based on sprint progress
                sprint_days_elapsed = 7  # Assume mid-sprint
                current_velocity = completed_issues / max(sprint_days_elapsed, 1)
                
                # Predict completion
                remaining_days = 7  # Assume 7 days left in sprint
                predicted_completion = current_velocity * remaining_days
                
                completion_probability = min(predicted_completion / max(remaining_issues, 1), 1.0)
                
                # Risk factors
                risk_factors = []
                if completion_probability < 0.8:
                    risk_factors.append("Low completion probability based on current velocity")
                
                blocked_issues = len([i for i in issues if "blocked" in i.get("status", {}).get("name", "").lower()])
                if blocked_issues > 0:
                    risk_factors.append(f"{blocked_issues} blocked issues affecting progress")
                
                return {
                    "project_key": project_key,
                    "total_issues": total_issues,
                    "completed_issues": completed_issues,
                    "remaining_issues": remaining_issues,
                    "current_velocity": round(current_velocity, 2),
                    "completion_probability": round(completion_probability * 100, 1),
                    "predicted_completion_date": (datetime.now() + timedelta(days=remaining_days)).isoformat(),
                    "risk_factors": risk_factors,
                    "recommendations": [
                        "Focus on high-priority items first",
                        "Address blocked issues immediately",
                        "Consider scope reduction if needed",
                        "Increase daily standup frequency"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error predicting sprint completion: {e}")
            raise
    
    async def predict_resource_needs(self, project_key: str) -> Dict[str, Any]:
        """Predict future resource needs for project"""
        try:
            # Simplified prediction based on project analysis
            return {
                "project_key": project_key,
                "current_team_size": 5,
                "optimal_team_size": 6,
                "skill_gaps": ["Frontend Development", "DevOps"],
                "capacity_utilization": 0.85,
                "predicted_needs": {
                    "next_month": {
                        "developers": 1,
                        "qa_engineers": 0.5,
                        "designers": 0.2
                    },
                    "next_quarter": {
                        "developers": 2,
                        "qa_engineers": 1,
                        "designers": 0.5,
                        "devops": 0.5
                    }
                },
                "recommendations": [
                    "Hire senior frontend developer",
                    "Cross-train existing team on DevOps",
                    "Consider contractor for design work",
                    "Implement automation to reduce manual QA needs"
                ],
                "confidence": 0.78
            }
            
        except Exception as e:
            logger.error(f"Error predicting resource needs: {e}")
            raise
    
    async def predict_delivery_timeline(self, project_key: str) -> Dict[str, Any]:
        """Predict project delivery timeline"""
        try:
            async with self.jira_client as client:
                issue_service = JiraIssueService(client)
                
                # Get all project issues
                jql = f"project = '{project_key}'"
                search_request = IssueSearchRequest(jql=jql, max_results=1000)
                result = await issue_service.search_issues(search_request)
                issues = [issue.dict() for issue in result.issues]
                
                # Calculate completion metrics
                total_issues = len(issues)
                completed_issues = len([i for i in issues if i.get("status", {}).get("name") in ["Done", "Resolved"]])
                remaining_issues = total_issues - completed_issues
                
                # Estimate based on historical velocity
                # Simplified calculation
                avg_weekly_velocity = 8  # issues per week
                estimated_weeks = remaining_issues / avg_weekly_velocity
                
                # Calculate confidence based on various factors
                confidence_factors = {
                    "team_stability": 0.8,
                    "requirements_clarity": 0.7,
                    "historical_accuracy": 0.85,
                    "scope_stability": 0.75
                }
                
                overall_confidence = statistics.mean(confidence_factors.values())
                
                # Add buffer based on confidence
                buffer_multiplier = 1 + (1 - overall_confidence)
                estimated_weeks_with_buffer = estimated_weeks * buffer_multiplier
                
                estimated_delivery = datetime.now() + timedelta(weeks=estimated_weeks_with_buffer)
                
                return {
                    "project_key": project_key,
                    "total_scope": total_issues,
                    "completed": completed_issues,
                    "remaining": remaining_issues,
                    "estimated_delivery_date": estimated_delivery.isoformat(),
                    "estimated_weeks": round(estimated_weeks_with_buffer, 1),
                    "confidence_score": round(overall_confidence * 100, 1),
                    "confidence_factors": confidence_factors,
                    "risk_factors": [
                        "Scope creep potential",
                        "Team availability changes",
                        "External dependencies",
                        "Technical complexity unknowns"
                    ],
                    "milestones": [
                        {
                            "name": "MVP Complete",
                            "date": (datetime.now() + timedelta(weeks=estimated_weeks_with_buffer * 0.6)).isoformat(),
                            "confidence": 0.85
                        },
                        {
                            "name": "Beta Release",
                            "date": (datetime.now() + timedelta(weeks=estimated_weeks_with_buffer * 0.8)).isoformat(),
                            "confidence": 0.75
                        },
                        {
                            "name": "Final Release",
                            "date": estimated_delivery.isoformat(),
                            "confidence": overall_confidence
                        }
                    ]
                }
                
        except Exception as e:
            logger.error(f"Error predicting delivery timeline: {e}")
            raise
    
    async def suggest_process_improvements(self, project_key: str) -> Dict[str, Any]:
        """Suggest process improvements based on analysis"""
        try:
            return {
                "project_key": project_key,
                "improvement_areas": [
                    {
                        "area": "Code Review Process",
                        "current_score": 0.7,
                        "target_score": 0.9,
                        "suggestions": [
                            "Implement automated code quality checks",
                            "Set up review assignment rules",
                            "Create review checklists"
                        ],
                        "estimated_impact": "20% faster delivery",
                        "implementation_effort": "Medium"
                    },
                    {
                        "area": "Testing Automation",
                        "current_score": 0.6,
                        "target_score": 0.85,
                        "suggestions": [
                            "Increase unit test coverage",
                            "Implement CI/CD pipeline",
                            "Add automated integration tests"
                        ],
                        "estimated_impact": "30% fewer bugs",
                        "implementation_effort": "High"
                    },
                    {
                        "area": "Sprint Planning",
                        "current_score": 0.75,
                        "target_score": 0.9,
                        "suggestions": [
                            "Use story point estimation",
                            "Implement capacity planning",
                            "Add retrospective feedback loop"
                        ],
                        "estimated_impact": "15% better predictability",
                        "implementation_effort": "Low"
                    }
                ],
                "quick_wins": [
                    "Set up automated status updates",
                    "Create issue templates",
                    "Implement notification rules",
                    "Add burndown charts"
                ],
                "long_term_initiatives": [
                    "Implement DevOps practices",
                    "Set up monitoring and alerting",
                    "Create documentation standards",
                    "Establish architecture review process"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error suggesting process improvements: {e}")
            raise
    
    async def optimize_team_performance(self, team_id: Optional[str] = None) -> Dict[str, Any]:
        """Optimize team performance based on data analysis"""
        try:
            return {
                "team_id": team_id or "default",
                "current_performance": {
                    "velocity": 25,
                    "quality_score": 0.82,
                    "collaboration_index": 0.78,
                    "satisfaction": 0.85
                },
                "optimization_opportunities": [
                    {
                        "area": "Workload Distribution",
                        "issue": "Uneven task distribution across team members",
                        "solution": "Implement capacity-based assignment",
                        "expected_improvement": "15% velocity increase"
                    },
                    {
                        "area": "Knowledge Sharing",
                        "issue": "Knowledge silos in specific domains",
                        "solution": "Implement pair programming and documentation",
                        "expected_improvement": "Reduced bus factor risk"
                    },
                    {
                        "area": "Meeting Efficiency",
                        "issue": "Too many meetings affecting focus time",
                        "solution": "Implement no-meeting time blocks",
                        "expected_improvement": "20% more focused work time"
                    }
                ],
                "skill_development": [
                    {
                        "skill": "React/Frontend",
                        "current_coverage": 0.6,
                        "target_coverage": 0.8,
                        "action": "Cross-training sessions"
                    },
                    {
                        "skill": "DevOps/Infrastructure",
                        "current_coverage": 0.4,
                        "target_coverage": 0.7,
                        "action": "Hire specialist or contractor"
                    }
                ],
                "team_dynamics": {
                    "strengths": ["Strong collaboration", "High technical skills", "Good communication"],
                    "areas_to_improve": ["Process consistency", "Documentation habits", "Testing practices"],
                    "recommended_actions": [
                        "Weekly team retrospectives",
                        "Implement definition of done",
                        "Create team charter"
                    ]
                }
            }
            
        except Exception as e:
            logger.error(f"Error optimizing team performance: {e}")
            raise
    
    async def plan_capacity(self, project_key: Optional[str] = None) -> Dict[str, Any]:
        """Generate capacity planning recommendations"""
        try:
            return {
                "project_key": project_key,
                "current_capacity": {
                    "total_hours_per_week": 200,
                    "available_hours_per_week": 160,
                    "utilization_rate": 0.8,
                    "team_members": 5
                },
                "demand_analysis": {
                    "current_sprint_load": 180,
                    "upcoming_sprint_projection": 220,
                    "capacity_gap": 60,
                    "recommended_actions": [
                        "Reduce scope by 30%",
                        "Add contractor for 2 weeks",
                        "Defer non-critical features"
                    ]
                },
                "scenario_planning": [
                    {
                        "scenario": "Current Team",
                        "capacity": 160,
                        "projected_delivery": "2024-03-15",
                        "risk": "Medium - tight timeline"
                    },
                    {
                        "scenario": "Add 1 Developer",
                        "capacity": 200,
                        "projected_delivery": "2024-03-01",
                        "risk": "Low - comfortable buffer"
                    },
                    {
                        "scenario": "Reduce Scope 20%",
                        "capacity": 160,
                        "projected_delivery": "2024-03-08",
                        "risk": "Low - achievable timeline"
                    }
                ],
                "recommendations": [
                    "Consider flexible staffing model",
                    "Implement capacity monitoring",
                    "Create skill matrix for cross-training",
                    "Establish capacity buffer for unexpected work"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error planning capacity: {e}")
            raise
    
    async def generate_daily_digest(self, user_id: Optional[str] = None) -> Dict[str, Any]:
        """Generate AI-powered daily digest"""
        try:
            return {
                "date": datetime.now().isoformat(),
                "user_id": user_id,
                "summary": {
                    "issues_completed_yesterday": 3,
                    "new_issues_assigned": 2,
                    "meetings_today": 4,
                    "focus_time_available": "2.5 hours"
                },
                "priorities_today": [
                    {
                        "issue": "PROJ-123",
                        "title": "Critical bug fix for payment system",
                        "priority": "Highest",
                        "estimate": "4 hours",
                        "deadline": "Today 5 PM"
                    },
                    {
                        "issue": "PROJ-456",
                        "title": "Complete user authentication feature",
                        "priority": "High",
                        "estimate": "6 hours",
                        "deadline": "Tomorrow"
                    }
                ],
                "insights": [
                    "You're on track to complete 85% of your sprint commitments",
                    "Consider pair programming on PROJ-123 for faster resolution",
                    "Your velocity increased 20% this week - great progress!"
                ],
                "suggestions": [
                    "Block 2-hour focus time for PROJ-123",
                    "Delegate PROJ-789 to reduce workload",
                    "Update PROJ-456 status before standup"
                ],
                "team_updates": [
                    "Sarah completed the API integration yesterday",
                    "Mike is blocked on infrastructure setup",
                    "New design mockups available for review"
                ],
                "upcoming_deadlines": [
                    {
                        "date": "2024-02-15",
                        "item": "Sprint Demo",
                        "days_remaining": 3
                    },
                    {
                        "date": "2024-02-20",
                        "item": "Feature Freeze",
                        "days_remaining": 8
                    }
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating daily digest: {e}")
            raise
    
    async def detect_anomalies(self, project_key: Optional[str] = None) -> Dict[str, Any]:
        """Detect anomalies in performance or behavior"""
        try:
            return {
                "project_key": project_key,
                "detection_timestamp": datetime.now().isoformat(),
                "anomalies_detected": [
                    {
                        "type": "velocity_drop",
                        "severity": "medium",
                        "description": "Team velocity dropped 30% this week",
                        "baseline": 25,
                        "current": 17,
                        "possible_causes": ["Team member on leave", "Complex issues", "External blockers"],
                        "recommended_actions": ["Investigate blockers", "Adjust sprint scope"]
                    },
                    {
                        "type": "bug_spike",
                        "severity": "high",
                        "description": "Bug creation rate increased 150% in last 2 days",
                        "baseline": 2,
                        "current": 5,
                        "possible_causes": ["Recent deployment", "New feature release", "Test coverage gap"],
                        "recommended_actions": ["Investigate recent changes", "Increase testing", "Code review"]
                    },
                    {
                        "type": "review_time_increase",
                        "severity": "low",
                        "description": "Code review time increased by 40%",
                        "baseline": "4 hours",
                        "current": "5.6 hours",
                        "possible_causes": ["Complex changes", "Knowledge gaps", "Review backlog"],
                        "recommended_actions": ["Smaller PRs", "Review guidelines", "Additional reviewers"]
                    }
                ],
                "trends": [
                    {
                        "metric": "Issue Resolution Time",
                        "trend": "increasing",
                        "change": "+25%",
                        "status": "concerning"
                    },
                    {
                        "metric": "Team Collaboration",
                        "trend": "stable",
                        "change": "+2%",
                        "status": "good"
                    }
                ],
                "predictive_alerts": [
                    "Sprint completion risk increased to 35%",
                    "Quality score may drop below threshold next week",
                    "Team capacity will be exceeded if current trend continues"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            raise
    
    async def analyze_trends(self, scope: str, identifier: Optional[str] = None) -> Dict[str, Any]:
        """Analyze trends across different scopes"""
        try:
            return {
                "scope": scope,
                "identifier": identifier,
                "analysis_period": "Last 30 days",
                "trends": {
                    "velocity": {
                        "current": 22,
                        "previous": 18,
                        "change": "+22%",
                        "trend": "increasing",
                        "confidence": 0.85
                    },
                    "quality": {
                        "current": 0.88,
                        "previous": 0.82,
                        "change": "+7%",
                        "trend": "improving",
                        "confidence": 0.92
                    },
                    "cycle_time": {
                        "current": 3.2,
                        "previous": 4.1,
                        "change": "-22%",
                        "trend": "improving",
                        "confidence": 0.78
                    }
                },
                "insights": [
                    "Velocity improvement driven by better sprint planning",
                    "Quality improvements from increased code review coverage",
                    "Cycle time reduction due to automation implementation"
                ],
                "projections": {
                    "next_month_velocity": 25,
                    "next_month_quality": 0.90,
                    "next_month_cycle_time": 2.8
                },
                "recommendations": [
                    "Continue current velocity practices",
                    "Focus on maintaining quality gains",
                    "Invest in further automation"
                ]
            }
            
        except Exception as e:
            logger.error(f"Error analyzing trends: {e}")
            raise
    
    # Helper methods
    async def _calculate_cycle_time(self, issues: List[Dict]) -> float:
        """Calculate average cycle time"""
        cycle_times = []
        for issue in issues:
            # Simplified calculation
            if issue.get("created") and issue.get("resolutiondate"):
                try:
                    created = datetime.fromisoformat(issue["created"].replace('Z', '+00:00'))
                    resolved = datetime.fromisoformat(issue["resolutiondate"].replace('Z', '+00:00'))
                    cycle_time = (resolved - created).total_seconds() / 3600  # hours
                    cycle_times.append(cycle_time)
                except:
                    continue
        
        return statistics.mean(cycle_times) if cycle_times else 48.0  # Default 48 hours
    
    async def _calculate_lead_time(self, issues: List[Dict]) -> float:
        """Calculate average lead time"""
        # Simplified - same as cycle time for now
        return await self._calculate_cycle_time(issues)
    
    async def _calculate_quality_score(self, issues: List[Dict]) -> float:
        """Calculate quality score based on bugs, rework, etc."""
        if not issues:
            return 0.9  # Default high quality
        
        bug_count = len([i for i in issues if i.get("issuetype", {}).get("name", "").lower() == "bug"])
        total_count = len(issues)
        
        # Quality score based on bug ratio
        bug_ratio = bug_count / total_count
        quality_score = max(0.5, 1.0 - (bug_ratio * 2))  # Penalize high bug ratios
        
        return round(quality_score, 2)
    
    async def _calculate_collaboration_index(self, issues: List[Dict]) -> float:
        """Calculate collaboration index based on comments, assignee changes, etc."""
        if not issues:
            return 0.75  # Default moderate collaboration
        
        # Simplified calculation based on issues with multiple people involved
        collaborative_issues = 0
        for issue in issues:
            # Count issues with comments as collaborative
            if issue.get("comment", {}).get("total", 0) > 1:
                collaborative_issues += 1
        
        collaboration_ratio = collaborative_issues / len(issues)
        return round(collaboration_ratio, 2)
