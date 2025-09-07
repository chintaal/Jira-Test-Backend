"""
Jira API Client
Core HTTP client for making requests to Jira API
"""
import asyncio
import logging
from typing import Dict, List, Optional, Any, Union
from urllib.parse import urljoin

import httpx
from fastapi import HTTPException

from .config import jira_settings, get_auth_headers, JIRA_ENDPOINTS, JIRA_ERROR_CODES

logger = logging.getLogger(__name__)

class JiraAPIError(Exception):
    """Custom exception for Jira API errors"""
    def __init__(self, status_code: int, message: str, response_data: dict = None):
        self.status_code = status_code
        self.message = message
        self.response_data = response_data or {}
        super().__init__(f"Jira API Error {status_code}: {message}")

class JiraClient:
    """Jira API HTTP client with rate limiting and error handling"""
    
    def __init__(self, settings=None):
        self.settings = settings or jira_settings
        self.client = None
        self._rate_limiter = asyncio.Semaphore(self.settings.rate_limit)
        
        if not self.settings.base_url:
            raise ValueError("Jira base URL is required. Set JIRA_DOMAIN or JIRA_BASE_URL")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(self.settings.timeout),
            headers=get_auth_headers(self.settings)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.client:
            await self.client.aclose()
    
    def _build_url(self, endpoint: str, **path_params) -> str:
        """Build full URL with path parameters"""
        # Replace path parameters in endpoint
        formatted_endpoint = endpoint.format(**path_params)
        return urljoin(self.settings.base_url, formatted_endpoint)
    
    def _handle_response(self, response: httpx.Response) -> dict:
        """Handle HTTP response and raise appropriate exceptions"""
        if response.status_code >= 400:
            error_message = JIRA_ERROR_CODES.get(response.status_code, "Unknown error")
            
            try:
                error_data = response.json()
                if isinstance(error_data, dict):
                    # Extract Jira error messages
                    if "errorMessages" in error_data:
                        error_message = "; ".join(error_data["errorMessages"])
                    elif "errors" in error_data:
                        error_message = "; ".join(error_data["errors"].values())
                    elif "message" in error_data:
                        error_message = error_data["message"]
            except:
                error_data = {"raw_response": response.text}
            
            raise JiraAPIError(response.status_code, error_message, error_data)
        
        try:
            return response.json()
        except:
            return {"text": response.text}
    
    async def _request(
        self, 
        method: str, 
        endpoint: str, 
        params: dict = None, 
        data: dict = None,
        **path_params
    ) -> dict:
        """Make HTTP request with rate limiting"""
        async with self._rate_limiter:
            url = self._build_url(endpoint, **path_params)
            
            logger.debug(f"Making {method} request to {url}")
            
            response = await self.client.request(
                method=method,
                url=url,
                params=params,
                json=data
            )
            
            return self._handle_response(response)
    
    async def get(self, endpoint: str, params: dict = None, **path_params) -> dict:
        """Make GET request"""
        return await self._request("GET", endpoint, params=params, **path_params)
    
    async def post(self, endpoint: str, data: dict = None, params: dict = None, **path_params) -> dict:
        """Make POST request"""
        return await self._request("POST", endpoint, params=params, data=data, **path_params)
    
    async def put(self, endpoint: str, data: dict = None, params: dict = None, **path_params) -> dict:
        """Make PUT request"""
        return await self._request("PUT", endpoint, params=params, data=data, **path_params)
    
    async def delete(self, endpoint: str, params: dict = None, **path_params) -> dict:
        """Make DELETE request"""
        return await self._request("DELETE", endpoint, params=params, **path_params)

# Singleton client instance
_jira_client_instance = None

async def get_jira_client() -> JiraClient:
    """Get or create Jira client instance"""
    global _jira_client_instance
    if _jira_client_instance is None:
        _jira_client_instance = JiraClient()
    return _jira_client_instance

# Utility functions for common operations
async def test_connection() -> dict:
    """Test Jira API connection"""
    async with JiraClient() as client:
        try:
            result = await client.get(JIRA_ENDPOINTS["myself"])
            return {
                "status": "connected",
                "user": result.get("displayName", "Unknown"),
                "email": result.get("emailAddress", "Unknown")
            }
        except JiraAPIError as e:
            return {
                "status": "error",
                "error": str(e),
                "status_code": e.status_code
            }

async def paginated_request(
    client: JiraClient,
    endpoint: str,
    params: dict = None,
    max_results: int = None,
    **path_params
) -> List[dict]:
    """Handle paginated requests automatically"""
    all_results = []
    start_at = 0
    page_size = min(max_results or jira_settings.default_page_size, jira_settings.max_page_size)
    
    while True:
        request_params = {
            "startAt": start_at,
            "maxResults": page_size,
            **(params or {})
        }
        
        response = await client.get(endpoint, params=request_params, **path_params)
        
        # Handle different response formats
        if "values" in response:
            # Standard pagination format
            items = response["values"]
            total = response.get("total", len(items))
            is_last = response.get("isLast", start_at + len(items) >= total)
        elif "issues" in response:
            # Search results format
            items = response["issues"]
            total = response.get("total", len(items))
            is_last = start_at + len(items) >= total
        else:
            # Direct array response
            items = response if isinstance(response, list) else [response]
            is_last = True
        
        all_results.extend(items)
        
        if is_last or (max_results and len(all_results) >= max_results):
            break
        
        start_at += page_size
    
    # Trim to max_results if specified
    if max_results:
        all_results = all_results[:max_results]
    
    return all_results
