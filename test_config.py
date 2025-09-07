#!/usr/bin/env python3

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("Environment variables:")
print(f"JIRA_DOMAIN: {os.getenv('JIRA_DOMAIN')}")
print(f"JIRA_EMAIL: {os.getenv('JIRA_EMAIL')}")
print(f"JIRA_API_TOKEN: {os.getenv('JIRA_API_TOKEN')[:20]}..." if os.getenv('JIRA_API_TOKEN') else "JIRA_API_TOKEN: None")

# Test settings
try:
    from jira_integration.config import jira_settings
    print(f"\nSettings loaded:")
    print(f"domain: {jira_settings.domain}")
    print(f"email: {jira_settings.email}")
    print(f"api_token: {jira_settings.api_token[:20]}..." if jira_settings.api_token else "api_token: None")
    print(f"base_url: {jira_settings.base_url}")
except Exception as e:
    print(f"Error loading settings: {e}")
