"""
Enhanced Pydantic schemas for AI-powered symptom extraction
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ExtractedSymptom(BaseModel):
    """Individual symptom with details"""
    name: str = Field(..., description="Name of the symptom")
    severity: int = Field(..., ge=1, le=5, description="Severity level 1-5")
    location: Optional[str] = Field(None, description="Body location of symptom")
    duration: Optional[str] = Field(None, description="How long the symptom has been present")
    description: Optional[str] = Field(None, description="Additional details about the symptom")


class SymptomAnalysis(BaseModel):
    """AI analysis of the symptom text"""
    extracted_symptoms: List[ExtractedSymptom] = Field(..., description="List of extracted symptoms")
    overall_severity: int = Field(..., ge=1, le=5, description="Overall severity score 1-5")
    urgency_level: str = Field(..., description="Urgency: low, medium, high, critical")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="AI confidence in analysis")
    potential_conditions: List[str] = Field(default_factory=list, description="Possible medical conditions")
    red_flags: List[str] = Field(default_factory=list, description="Warning signs or red flags")


class CareRecommendations(BaseModel):
    """AI-generated care recommendations"""
    immediate_actions: List[str] = Field(..., description="Actions to take immediately")
    home_care: List[str] = Field(default_factory=list, description="Home care instructions")
    when_to_seek_help: List[str] = Field(..., description="When to seek medical attention")
    follow_up_required: bool = Field(..., description="Whether follow-up care is needed")
    estimated_wait_time: str = Field(..., description="Estimated time to seek care")


class EnhancedSymptomResponse(BaseModel):
    """Complete response with structured symptom data"""
    case_id: str = Field(..., description="Unique case identifier")
    original_text: str = Field(..., description="Original symptom text")
    analysis: SymptomAnalysis = Field(..., description="AI analysis results")
    recommendations: CareRecommendations = Field(..., description="Care recommendations")
    timestamp: str = Field(..., description="Analysis timestamp")
    processing_time_ms: int = Field(..., description="Processing time in milliseconds")
