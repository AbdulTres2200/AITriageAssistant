"""
Comprehensive triage report endpoint
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))

from fastapi import APIRouter, HTTPException, Request
from shared.schemas.symptom import SymptomInput
from shared.schemas.simple_symptom import SimpleSymptomResponse
from shared.schemas.triage_report import TriageReport
from core.services.simple_symptom_extractor import SimpleSymptomExtractor
from core.services.triage_report_generator import TriageReportGenerator

router = APIRouter()
symptom_extractor = SimpleSymptomExtractor()
triage_generator = TriageReportGenerator()


@router.post("/comprehensive-report", response_model=TriageReport)
async def generate_comprehensive_triage_report(
    symptom_input: SymptomInput,
    request: Request
):
    """
    Generate comprehensive triage report with location-aware recommendations
    
    This endpoint:
    1. Extracts symptoms from free text
    2. Generates detailed triage report
    3. Provides location-specific recommendations
    4. Suggests home remedies, medications, and healthcare facilities
    5. Includes emergency contacts and care instructions
    """
    try:
        # Step 1: Extract symptoms
        print("🔍 Extracting symptoms...")
        symptom_result = symptom_extractor.extract_symptoms(symptom_input.symptoms)
        
        # Convert to dict format for triage generator
        extracted_symptoms = []
        for symptom in symptom_result.symptoms:
            extracted_symptoms.append({
                "name": symptom.name,
                "severity": symptom.severity,
                "location": symptom.location,
                "duration": symptom.duration,
                "category": symptom.category
            })
        
        # Step 2: Get user IP for location detection
        user_ip = None
        if hasattr(request, 'client') and request.client:
            user_ip = request.client.host
        
        # Step 3: Generate comprehensive triage report
        print("📋 Generating comprehensive triage report...")
        triage_report = triage_generator.generate_triage_report(
            original_symptoms=symptom_input.symptoms,
            extracted_symptoms=extracted_symptoms,
            user_ip=user_ip
        )
        
        return triage_report
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating triage report: {str(e)}"
        )


@router.post("/quick-analysis", response_model=SimpleSymptomResponse)
async def quick_symptom_analysis(symptom_input: SymptomInput):
    """
    Quick symptom analysis (original endpoint for backward compatibility)
    """
    try:
        result = symptom_extractor.extract_symptoms(symptom_input.symptoms)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing symptoms: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for triage service"""
    return {
        "status": "healthy", 
        "service": "comprehensive-triage",
        "features": [
            "symptom_extraction",
            "triage_report_generation", 
            "location_awareness",
            "emergency_contacts",
            "healthcare_facilities",
            "home_remedies",
            "medication_suggestions"
        ]
    }

