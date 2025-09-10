"""
Simple AI processor for symptom analysis
"""

import re
import time
import sys
import os
from typing import List

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from shared.schemas.symptom import SymptomInput, SymptomResponse


class SymptomAIProcessor:
    """Simple AI processor for analyzing symptoms"""
    
    def __init__(self):
        # Simple keyword-based analysis for now
        self.critical_keywords = [
            "chest pain", "heart attack", "stroke", "unconscious", "bleeding heavily",
            "can't breathe", "severe pain", "emergency", "urgent", "critical"
        ]
        
        self.high_priority_keywords = [
            "fever", "high temperature", "severe headache", "dizziness", "nausea",
            "vomiting", "diarrhea", "pain", "swelling", "infection"
        ]
        
        self.medium_priority_keywords = [
            "cough", "cold", "sore throat", "fatigue", "mild pain", "stomach ache"
        ]

    def analyze_symptoms(self, symptom_input: SymptomInput) -> SymptomResponse:
        """Analyze symptoms and return triage recommendation"""
        start_time = time.time()
        
        symptoms_text = symptom_input.symptoms.lower()
        
        # Simple keyword matching
        priority = self._determine_priority(symptoms_text)
        recommendations = self._get_recommendations(priority, symptoms_text)
        confidence = self._calculate_confidence(symptoms_text)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return SymptomResponse(
            priority=priority,
            recommendations=recommendations,
            confidence=confidence
        )
    
    def _determine_priority(self, symptoms_text: str) -> str:
        """Determine priority level based on symptoms"""
        if any(keyword in symptoms_text for keyword in self.critical_keywords):
            return "critical"
        elif any(keyword in symptoms_text for keyword in self.high_priority_keywords):
            return "high"
        elif any(keyword in symptoms_text for keyword in self.medium_priority_keywords):
            return "medium"
        else:
            return "low"
    
    def _get_recommendations(self, priority: str, symptoms_text: str) -> List[str]:
        """Get recommendations based on priority"""
        if priority == "critical":
            return [
                "Seek immediate emergency medical attention",
                "Call emergency services (911) if needed",
                "Do not delay medical care"
            ]
        elif priority == "high":
            return [
                "Schedule an appointment with a healthcare provider soon",
                "Monitor symptoms closely",
                "Seek medical attention if symptoms worsen"
            ]
        elif priority == "medium":
            return [
                "Consider scheduling a doctor's appointment",
                "Monitor symptoms and rest",
                "Use over-the-counter medications if appropriate"
            ]
        else:
            return [
                "Monitor symptoms at home",
                "Get plenty of rest and fluids",
                "Contact healthcare provider if symptoms persist or worsen"
            ]
    
    def _calculate_confidence(self, symptoms_text: str) -> float:
        """Calculate confidence score based on symptom clarity"""
        # Simple confidence calculation based on text length and keyword matches
        base_confidence = 0.7
        
        # Increase confidence if text is detailed
        if len(symptoms_text) > 100:
            base_confidence += 0.1
        
        # Increase confidence if multiple keywords are found
        keyword_count = sum(1 for keyword in 
                          self.critical_keywords + self.high_priority_keywords + self.medium_priority_keywords
                          if keyword in symptoms_text)
        
        if keyword_count > 1:
            base_confidence += 0.1
        
        return min(base_confidence, 1.0)
