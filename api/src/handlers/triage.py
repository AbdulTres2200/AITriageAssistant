"""
Triage endpoint for symptom analysis
"""

import json
from fastapi import APIRouter, HTTPException
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))

from shared.schemas.symptom import SymptomInput
from shared.schemas.simple_symptom import SimpleSymptomResponse
from core.services.simple_symptom_extractor import SimpleSymptomExtractor

router = APIRouter()
symptom_extractor = SimpleSymptomExtractor()


@router.post("/analyze", response_model=SimpleSymptomResponse)
async def analyze_symptoms(symptom_input: SymptomInput):
    """
    Extract symptoms from free text input and return simple JSON with symptom data
    
    Example:
    {
        "symptoms": "I have been experiencing severe chest pain for the last hour, 
                   along with shortness of breath and dizziness."
    }
    
    Returns:
    {
        "symptoms": [
            {
                "name": "chest pain",
                "severity": 4,
                "location": "chest",
                "duration": "1 hour"
            },
            {
                "name": "shortness of breath", 
                "severity": 3,
                "location": "lungs",
                "duration": "1 hour"
            }
        ],
        "total_symptoms": 2,
        "overall_severity": 4
    }
    """
    try:
        # Extract symptoms using simple AI extractor
        result = symptom_extractor.extract_symptoms(symptom_input.symptoms)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error extracting symptoms: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check for triage service"""
    return {"status": "healthy", "service": "triage"}
