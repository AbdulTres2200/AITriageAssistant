"""
AI-powered symptom extraction service using OpenAI
"""

import json
import time
import os
from typing import Dict, Any
from openai import OpenAI
from shared.schemas.symptom_extraction import (
    ExtractedSymptom, 
    SymptomAnalysis, 
    CareRecommendations, 
    EnhancedSymptomResponse
)


class SymptomExtractor:
    """AI service for extracting and analyzing symptoms from free text"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-3.5-turbo"
    
    def extract_symptoms(self, symptom_text: str) -> EnhancedSymptomResponse:
        """Extract structured symptom data from free text"""
        start_time = time.time()
        
        try:
            # Create AI prompt for symptom extraction
            prompt = self._create_extraction_prompt(symptom_text)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a medical AI assistant that extracts and analyzes symptoms from patient descriptions. Always respond with valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            
            # Parse AI response
            ai_response = response.choices[0].message.content
            extracted_data = json.loads(ai_response)
            
            # Create structured response
            processing_time = int((time.time() - start_time) * 1000)
            
            return self._create_structured_response(
                symptom_text, 
                extracted_data, 
                processing_time
            )
            
        except Exception as e:
            # Fallback to simple analysis if AI fails
            return self._fallback_analysis(symptom_text, start_time)
    
    def _create_extraction_prompt(self, symptom_text: str) -> str:
        """Create AI prompt for symptom extraction"""
        return f"""
Analyze this patient's symptom description and extract structured information:

"{symptom_text}"

Extract the following information and return as JSON:

{{
    "symptoms": [
        {{
            "name": "symptom name",
            "severity": 1-5,
            "location": "body location",
            "duration": "how long",
            "description": "additional details"
        }}
    ],
    "overall_severity": 1-5,
    "urgency_level": "low/medium/high/critical",
    "confidence_score": 0.0-1.0,
    "potential_conditions": ["possible conditions"],
    "red_flags": ["warning signs"],
    "immediate_actions": ["actions to take now"],
    "home_care": ["home care instructions"],
    "when_to_seek_help": ["when to get medical help"],
    "follow_up_required": true/false,
    "estimated_wait_time": "time to seek care"
}}

Guidelines:
- Severity: 1=mild, 2=moderate, 3=significant, 4=severe, 5=critical
- Urgency: low=can wait days, medium=can wait hours, high=seek care soon, critical=emergency
- Be conservative with severity and urgency assessments
- Include common conditions that match the symptoms
- Flag any emergency symptoms (chest pain, difficulty breathing, etc.)
"""
    
    def _create_structured_response(
        self, 
        original_text: str, 
        extracted_data: Dict[str, Any], 
        processing_time: int
    ) -> EnhancedSymptomResponse:
        """Create structured response from AI data"""
        
        # Extract symptoms
        symptoms = []
        for symptom_data in extracted_data.get("symptoms", []):
            symptoms.append(ExtractedSymptom(
                name=symptom_data.get("name", ""),
                severity=symptom_data.get("severity", 1),
                location=symptom_data.get("location"),
                duration=symptom_data.get("duration"),
                description=symptom_data.get("description")
            ))
        
        # Create analysis
        analysis = SymptomAnalysis(
            extracted_symptoms=symptoms,
            overall_severity=extracted_data.get("overall_severity", 1),
            urgency_level=extracted_data.get("urgency_level", "low"),
            confidence_score=extracted_data.get("confidence_score", 0.8),
            potential_conditions=extracted_data.get("potential_conditions", []),
            red_flags=extracted_data.get("red_flags", [])
        )
        
        # Create recommendations
        recommendations = CareRecommendations(
            immediate_actions=extracted_data.get("immediate_actions", []),
            home_care=extracted_data.get("home_care", []),
            when_to_seek_help=extracted_data.get("when_to_seek_help", []),
            follow_up_required=extracted_data.get("follow_up_required", False),
            estimated_wait_time=extracted_data.get("estimated_wait_time", "24-48 hours")
        )
        
        return EnhancedSymptomResponse(
            case_id=f"CASE-{int(time.time())}",
            original_text=original_text,
            analysis=analysis,
            recommendations=recommendations,
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            processing_time_ms=processing_time
        )
    
    def _fallback_analysis(self, symptom_text: str, start_time: float) -> EnhancedSymptomResponse:
        """Fallback analysis when AI fails"""
        processing_time = int((time.time() - start_time) * 1000)
        
        # Simple keyword-based analysis
        text_lower = symptom_text.lower()
        
        # Determine severity based on keywords
        severity = 1
        urgency = "low"
        
        if any(word in text_lower for word in ["severe", "intense", "unbearable", "excruciating"]):
            severity = 4
            urgency = "high"
        elif any(word in text_lower for word in ["moderate", "significant", "noticeable"]):
            severity = 3
            urgency = "medium"
        elif any(word in text_lower for word in ["mild", "slight", "minor"]):
            severity = 2
            urgency = "low"
        
        # Check for emergency keywords
        if any(word in text_lower for word in ["chest pain", "heart attack", "stroke", "can't breathe", "unconscious"]):
            severity = 5
            urgency = "critical"
        
        # Create fallback response
        symptoms = [ExtractedSymptom(
            name="General symptoms",
            severity=severity,
            description=symptom_text[:100] + "..." if len(symptom_text) > 100 else symptom_text
        )]
        
        analysis = SymptomAnalysis(
            extracted_symptoms=symptoms,
            overall_severity=severity,
            urgency_level=urgency,
            confidence_score=0.6,
            potential_conditions=["General medical condition"],
            red_flags=[]
        )
        
        recommendations = CareRecommendations(
            immediate_actions=["Monitor symptoms closely"],
            home_care=["Rest and stay hydrated"],
            when_to_seek_help=["If symptoms worsen or persist"],
            follow_up_required=True,
            estimated_wait_time="24-48 hours"
        )
        
        return EnhancedSymptomResponse(
            case_id=f"CASE-{int(time.time())}",
            original_text=symptom_text,
            analysis=analysis,
            recommendations=recommendations,
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            processing_time_ms=processing_time
        )
