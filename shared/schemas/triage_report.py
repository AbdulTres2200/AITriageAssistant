"""
Comprehensive triage report schemas for AI-powered medical recommendations
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class LocationInfo(BaseModel):
    """Location information extracted from text or IP"""
    city: Optional[str] = Field(None, description="City name")
    state: Optional[str] = Field(None, description="State or province")
    country: Optional[str] = Field(None, description="Country name")
    coordinates: Optional[Dict[str, float]] = Field(None, description="Latitude and longitude")
    source: str = Field(..., description="Source: 'text' or 'ip' or 'unknown'")


class EmergencyContact(BaseModel):
    """Emergency contact information"""
    name: str = Field(..., description="Contact name (e.g., 'Emergency Services')")
    number: str = Field(..., description="Phone number")
    type: str = Field(..., description="Type: 'emergency', 'ambulance', 'poison_control', 'mental_health'")
    description: str = Field(..., description="When to use this contact")


class HealthcareFacility(BaseModel):
    """Healthcare facility information"""
    name: str = Field(..., description="Facility name")
    type: str = Field(..., description="Type: 'hospital', 'clinic', 'urgent_care', 'specialist'")
    address: str = Field(..., description="Full address")
    phone: Optional[str] = Field(None, description="Phone number")
    distance: Optional[str] = Field(None, description="Distance from user location")
    specialties: List[str] = Field(default_factory=list, description="Medical specialties")
    rating: Optional[str] = Field(None, description="Quality rating or recommendation")
    estimated_wait_time: Optional[str] = Field(None, description="Estimated wait time")


class HomeRemedy(BaseModel):
    """Home remedy suggestion"""
    name: str = Field(..., description="Remedy name")
    description: str = Field(..., description="How to apply the remedy")
    duration: str = Field(..., description="How long to use")
    frequency: str = Field(..., description="How often to apply")
    warnings: List[str] = Field(default_factory=list, description="Warnings or precautions")


class MedicationSuggestion(BaseModel):
    """Medication suggestion"""
    name: str = Field(..., description="Medication name")
    type: str = Field(..., description="Type: 'otc', 'prescription', 'natural'")
    dosage: Optional[str] = Field(None, description="Recommended dosage")
    duration: Optional[str] = Field(None, description="How long to take")
    warnings: List[str] = Field(default_factory=list, description="Warnings or side effects")
    requires_prescription: bool = Field(..., description="Whether prescription is required")


class CareInstructions(BaseModel):
    """Detailed care instructions"""
    immediate_actions: List[str] = Field(..., description="Actions to take immediately")
    home_care: List[str] = Field(default_factory=list, description="Home care instructions")
    monitoring: List[str] = Field(default_factory=list, description="What to monitor")
    when_to_seek_help: List[str] = Field(..., description="When to seek medical attention")
    follow_up: List[str] = Field(default_factory=list, description="Follow-up care instructions")
    restrictions: List[str] = Field(default_factory=list, description="Activity restrictions")


class TriageReport(BaseModel):
    """Comprehensive triage report"""
    case_id: str = Field(..., description="Unique case identifier")
    timestamp: datetime = Field(..., description="Report generation timestamp")
    
    # Patient information
    original_symptoms: str = Field(..., description="Original symptom text")
    extracted_symptoms: List[Dict[str, Any]] = Field(..., description="Extracted symptoms from previous analysis")
    
    # Location information
    location: Optional[LocationInfo] = Field(None, description="Patient location information")
    
    # Triage assessment
    priority_level: str = Field(..., description="Priority: 'low', 'medium', 'high', 'critical'")
    urgency_score: int = Field(..., ge=1, le=10, description="Urgency score 1-10")
    estimated_severity: str = Field(..., description="Estimated condition severity")
    potential_conditions: List[str] = Field(default_factory=list, description="Possible medical conditions")
    
    # Recommendations
    care_instructions: CareInstructions = Field(..., description="Detailed care instructions")
    home_remedies: List[HomeRemedy] = Field(default_factory=list, description="Home remedy suggestions")
    medication_suggestions: List[MedicationSuggestion] = Field(default_factory=list, description="Medication recommendations")
    
    # Emergency and healthcare
    emergency_contacts: List[EmergencyContact] = Field(default_factory=list, description="Emergency contact numbers")
    healthcare_facilities: List[HealthcareFacility] = Field(default_factory=list, description="Recommended healthcare facilities")
    
    # Additional information
    red_flags: List[str] = Field(default_factory=list, description="Warning signs to watch for")
    comfort_measures: List[str] = Field(default_factory=list, description="Comfort and pain relief measures")
    prevention_tips: List[str] = Field(default_factory=list, description="Prevention tips for future")
    
    # AI metadata
    ai_confidence: float = Field(..., ge=0.0, le=1.0, description="AI confidence in assessment")
    processing_time_ms: int = Field(..., description="Processing time in milliseconds")
    ai_model_used: str = Field(..., description="AI model used for analysis")
