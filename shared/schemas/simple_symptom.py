"""
Simple Pydantic schemas for basic symptom extraction
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class SimpleSymptom(BaseModel):
    """Individual symptom with enhanced details"""
    name: str = Field(..., description="Name of the symptom")
    severity: int = Field(..., ge=1, le=5, description="Severity level 1-5")
    location: Optional[str] = Field(None, description="Body location of symptom")
    duration: Optional[str] = Field(None, description="How long the symptom has been present")
    category: Optional[str] = Field(None, description="Symptom category: pain/respiratory/neurological/digestive/cardiovascular/other")


class SimpleSymptomResponse(BaseModel):
    """Enhanced response with extracted symptoms and analysis"""
    symptoms: List[SimpleSymptom] = Field(..., description="List of extracted symptoms")
    total_symptoms: int = Field(..., description="Total number of symptoms found")
    overall_severity: int = Field(..., ge=1, le=5, description="Overall severity score 1-5")
    urgency: str = Field(..., description="Urgency level: low/medium/high/critical")
    categories: List[str] = Field(default_factory=list, description="Unique symptom categories found")
