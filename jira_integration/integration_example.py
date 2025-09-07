"""
Integration Example: Adding Jira Integration to Existing SpikedAI Backend

This file demonstrates how to integrate the Jira middleware module 
with the existing FastAPI application without modifying the main.py file.

Option 1: Create a new main file that imports the existing app
Option 2: Modify main.py directly (shown in comments)
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import the existing app setup
from main import app as existing_app, lifespan

# Import Jira integration
from jira_integration import setup_jira_integration, get_jira_status

logger = logging.getLogger(__name__)

# Option 1: Extend the existing app
def setup_extended_app() -> FastAPI:
    """
    Setup the extended app with Jira integration
    This approach doesn't modify the existing main.py
    """
    # Get the existing app
    app = existing_app
    
    # Add Jira integration
    try:
        setup_jira_integration(app, prefix="/api/v1")
        logger.info("Jira integration added successfully")
        
        # Optional: Add a status endpoint
        @app.get("/api/v1/jira-status")
        async def jira_integration_status():
            """Get Jira integration status"""
            return get_jira_status()
            
    except Exception as e:
        logger.error(f"Failed to setup Jira integration: {e}")
        # Continue without Jira integration rather than failing startup
    
    return app

# Create the extended app
app = setup_extended_app()

# Option 2: Direct modification of main.py (reference only)
"""
To integrate directly into main.py, add these lines after the existing routers:

```python
# Add to imports at the top of main.py
from jira_integration import setup_jira_integration, get_jira_status

# Add after the existing router includes
try:
    setup_jira_integration(app, prefix="/api/v1")
    logger.info("Jira integration enabled")
    
    @app.get("/api/v1/jira-status")
    async def jira_integration_status():
        return get_jira_status()
        
except Exception as e:
    logger.warning(f"Jira integration disabled: {e}")
```
"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "integration_example:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True
    )
