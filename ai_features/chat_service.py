"""
AI Chat Service for Jira Management
Advanced conversational AI with context awareness
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import openai
from openai import OpenAI

from .models import ChatMessage, ChatResponse
from jira_integration.client import JiraClient
from jira_integration.services import JiraIssueService, JiraProjectService

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self):
        self.client: Optional[OpenAI] = None
        self.conversation_history: Dict[str, List[Dict]] = {}
        self.jira_client = None
        
    async def initialize(self):
        """Initialize OpenAI client"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.warning("OpenAI API key not found. AI features will be limited.")
            return
            
        self.client = OpenAI(api_key=api_key)
        self.jira_client = JiraClient()
        logger.info("Chat service initialized successfully")
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI assistant"""
        return """You are an AI assistant specialized in Jira project management and team collaboration. 
        You help teams manage their work more effectively by:
        
        1. Analyzing Jira data to provide insights
        2. Suggesting workflow improvements
        3. Identifying blockers and bottlenecks
        4. Providing team performance analytics
        5. Automating routine tasks
        6. Predicting project timelines
        7. Optimizing resource allocation
        
        You have access to real-time Jira data and can perform actions like:
        - Creating and updating issues
        - Searching and filtering issues
        - Analyzing team performance
        - Generating reports and summaries
        - Suggesting process improvements
        
        Always be helpful, concise, and actionable in your responses. When suggesting actions, 
        provide specific steps the user can take. Focus on practical solutions that improve 
        team productivity and project outcomes."""
    
    async def chat(self, message: ChatMessage) -> ChatResponse:
        """Process chat message and return AI response"""
        if not self.client:
            return ChatResponse(
                response="AI features are not available. Please configure OpenAI API key.",
                confidence=0.0
            )
        
        try:
            # Get conversation history
            user_id = message.user_id or "default"
            history = self.conversation_history.get(user_id, [])
            
            # Prepare context with Jira data if needed
            context = await self._prepare_context(message)
            
            # Build messages for OpenAI
            messages = [
                {"role": "system", "content": self._get_system_prompt()}
            ]
            
            # Add conversation history
            messages.extend(history[-10:])  # Keep last 10 messages for context
            
            # Add current message with context
            user_message = message.message
            if context:
                user_message += f"\n\nContext: {json.dumps(context, default=str)}"
            
            messages.append({"role": "user", "content": user_message})
            
            # Get AI response
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=1000,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            # Update conversation history
            history.extend([
                {"role": "user", "content": message.message},
                {"role": "assistant", "content": ai_response}
            ])
            self.conversation_history[user_id] = history
            
            # Extract suggested actions
            suggested_actions = self._extract_suggested_actions(ai_response)
            
            return ChatResponse(
                response=ai_response,
                suggested_actions=suggested_actions,
                jira_data=context,
                confidence=0.9
            )
            
        except Exception as e:
            logger.error(f"Chat service error: {e}")
            return ChatResponse(
                response="I'm sorry, I encountered an error processing your request. Please try again.",
                confidence=0.0
            )
    
    async def _prepare_context(self, message: ChatMessage) -> Optional[Dict[str, Any]]:
        """Prepare context by fetching relevant Jira data"""
        if not message.context:
            return None
        
        context = {}
        
        try:
            # If user mentions specific projects, issues, or users, fetch that data
            if "project" in message.message.lower():
                projects = await self._get_projects_context()
                context["projects"] = projects
            
            if "issue" in message.message.lower() or "ticket" in message.message.lower():
                recent_issues = await self._get_recent_issues_context()
                context["recent_issues"] = recent_issues
            
            if "team" in message.message.lower() or "user" in message.message.lower():
                users = await self._get_users_context()
                context["users"] = users
            
            return context if context else None
            
        except Exception as e:
            logger.error(f"Error preparing context: {e}")
            return None
    
    async def _get_projects_context(self) -> List[Dict]:
        """Get recent projects for context"""
        try:
            async with self.jira_client as client:
                service = JiraProjectService(client)
                projects = await service.list_projects(max_results=5)
                return [{"key": p.key, "name": p.name, "lead": p.lead} for p in projects]
        except:
            return []
    
    async def _get_recent_issues_context(self) -> List[Dict]:
        """Get recent issues for context"""
        try:
            from jira_integration.models import IssueSearchRequest
            async with self.jira_client as client:
                service = JiraIssueService(client)
                search_request = IssueSearchRequest(
                    jql="order by updated DESC",
                    max_results=10
                )
                result = await service.search_issues(search_request)
                return [{"key": issue.key, "summary": issue.summary, "status": issue.status} 
                       for issue in result.issues]
        except:
            return []
    
    async def _get_users_context(self) -> List[Dict]:
        """Get team members for context"""
        try:
            from jira_integration.services import JiraMetadataService
            async with self.jira_client as client:
                service = JiraMetadataService(client)
                current_user = await service.get_current_user()
                return [{"accountId": current_user.get("accountId"), 
                        "displayName": current_user.get("displayName")}]
        except:
            return []
    
    def _extract_suggested_actions(self, response: str) -> List[str]:
        """Extract actionable suggestions from AI response"""
        actions = []
        lines = response.split('\n')
        
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['should', 'recommend', 'suggest', 'try', 'consider']):
                if len(line) > 20 and len(line) < 200:  # Reasonable action length
                    actions.append(line)
        
        return actions[:5]  # Limit to 5 suggestions
    
    async def get_conversation_history(self, user_id: str) -> List[Dict]:
        """Get conversation history for a user"""
        return self.conversation_history.get(user_id, [])
    
    async def clear_conversation(self, user_id: str):
        """Clear conversation history for a user"""
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]
