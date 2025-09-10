"""
Simple Pydantic schemas for symptom analysis
"""

from typing import List
from pydantic import BaseModel, Field


class SymptomInput(BaseModel):
    """Simple input schema for free text symptoms"""
    symptoms: str = Field(
        ..., 
        min_length=10, 
        max_length=1000,
        description="Describe your symptoms and how you're feeling"
    )


class SymptomResponse(BaseModel):
    """Simple response schema for symptom analysis"""
    priority: str = Field(..., description="Priority level: low, medium, high, critical")
    recommendations: List[str] = Field(..., description="Recommended actions")
    confidence: float = Field(..., ge=0.0, le=1.0, description="AI confidence score")
