"""
Enhanced Jira AI Chatbot Backend
FastAPI application with AI capabilities for Jira management
"""
import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Local imports
from jira_integration.main import setup_jira_integration, lifespan as jira_lifespan
from jira_integration.router import router as jira_router

# AI imports
from ai_features.router import router as ai_router
from ai_features.chat_service import ChatService

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def app_lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("Starting Jira AI Chatbot Backend...")
    
    # Initialize Jira integration
    async with jira_lifespan(app):
        # Initialize AI services
        chat_service = ChatService()
        await chat_service.initialize()
        app.state.chat_service = chat_service
        
        logger.info("All services initialized successfully!")
        yield
    
    logger.info("Shutting down Jira AI Chatbot Backend...")

def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Jira AI Chatbot",
        description="AI-powered chatbot for Jira project management and team collaboration",
        version="1.0.0",
        lifespan=app_lifespan
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify your frontend domain
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(jira_router, prefix="/api/v1")
    app.include_router(ai_router, prefix="/api/v1")
    
    # Health check endpoints
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "service": "Jira AI Chatbot",
            "version": "1.0.0"
        }
    
    @app.get("/api/v1/health")
    async def api_health_check():
        return {
            "status": "healthy",
            "service": "Jira AI Chatbot API",
            "version": "1.0.0"
        }
    
    # Serve static files for frontend
    if os.path.exists("frontend/build"):
        app.mount("/static", StaticFiles(directory="frontend/build/static"), name="static")
        
        @app.get("/")
        async def serve_frontend():
            return FileResponse("frontend/build/index.html")
    
    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("APP_PORT", 9000))
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
