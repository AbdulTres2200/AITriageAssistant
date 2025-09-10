"""
Pydantic schemas for triage-related data models
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class PatientData(BaseModel):
    """Patient information schema"""
    age: Optional[int] = Field(None, ge=0, le=150, description="Patient age")
    gender: Optional[str] = Field(None, description="Patient gender")
    weight: Optional[float] = Field(None, ge=0, description="Patient weight in kg")
    height: Optional[float] = Field(None, ge=0, description="Patient height in cm")


class VitalSigns(BaseModel):
    """Vital signs schema"""
    blood_pressure_systolic: Optional[int] = Field(None, ge=50, le=300)
    blood_pressure_diastolic: Optional[int] = Field(None, ge=30, le=200)
    heart_rate: Optional[int] = Field(None, ge=30, le=300)
    temperature: Optional[float] = Field(None, ge=30.0, le=45.0)
    respiratory_rate: Optional[int] = Field(None, ge=5, le=60)
    oxygen_saturation: Optional[float] = Field(None, ge=0.0, le=100.0)


class TriageRequest(BaseModel):
    """Request schema for triage processing"""
    patient_data: PatientData
    symptoms: List[str] = Field(..., min_items=1, description="List of symptoms")
    vital_signs: Optional[VitalSigns] = None
    medical_history: Optional[List[str]] = Field(default_factory=list)
    current_medications: Optional[List[str]] = Field(default_factory=list)
    allergies: Optional[List[str]] = Field(default_factory=list)
    chief_complaint: Optional[str] = Field(None, description="Primary complaint")


class TriageResult(BaseModel):
    """Triage analysis result schema"""
    priority: str = Field(..., description="Priority level: low, medium, high, critical")
    estimated_wait_time: str = Field(..., description="Estimated wait time")
    recommended_actions: List[str] = Field(..., description="Recommended actions")
    risk_factors: List[str] = Field(default_factory=list, description="Identified risk factors")
    confidence: float = Field(..., ge=0.0, le=1.0, description="AI confidence score")


class TriageResponse(BaseModel):
    """Response schema for triage processing"""
    case_id: str = Field(..., description="Unique case identifier")
    triage_result: TriageResult
    timestamp: str = Field(..., description="Processing timestamp")
    success: bool = Field(True, description="Processing success status")


class TriageRecommendation(BaseModel):
    """Schema for triage recommendations"""
    priority: str = Field(..., description="Recommended priority level")
    suggested_tests: List[str] = Field(..., description="Suggested diagnostic tests")
    immediate_actions: List[str] = Field(..., description="Immediate actions to take")
    follow_up_required: bool = Field(..., description="Whether follow-up is required")


class TriageStatusUpdate(BaseModel):
    """Schema for updating triage case status"""
    status: Optional[str] = Field(None, description="New status")
    notes: Optional[str] = Field(None, description="Additional notes")
    updated_by: Optional[str] = Field(None, description="Who updated the status")
