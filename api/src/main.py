"""
AI Triage Assistant - FastAPI Application
Main application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from src.handlers.triage import router as triage_router
from src.handlers.triage_report import router as triage_report_router

app = FastAPI(
    title="AI Triage Assistant",
    description="An AI-powered triage assistant for medical and emergency response scenarios with comprehensive triage reports",
    version="2.0.0"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "AI Triage Assistant API",
        "version": "2.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "quick_analysis": "/triage/analyze",
            "comprehensive_report": "/api/v1/triage/comprehensive-report"
        }
    }

# Include triage routes
app.include_router(triage_router, prefix="/triage", tags=["triage"])
app.include_router(triage_report_router, prefix="/api/v1/triage", tags=["comprehensive-triage"])

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "API is running"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
