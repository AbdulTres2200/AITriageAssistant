"""
Simple AI-powered symptom extraction service using OpenAI
"""

import json
import time
import os
from typing import Dict, Any, List
from openai import OpenAI
from shared.schemas.simple_symptom import SimpleSymptom, SimpleSymptomResponse

# Load environment variables from .env.local if it exists
def load_env_local():
    """Load environment variables from .env.local file"""
    env_local_path = os.path.join(os.path.dirname(__file__), '../../.env.local')
    if os.path.exists(env_local_path):
        with open(env_local_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value

# Load .env.local at module import
load_env_local()


class SimpleSymptomExtractor:
    """Simple AI service for extracting symptoms from free text"""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            self.client = OpenAI(api_key=api_key)
            self.model = "gpt-3.5-turbo-1106"  # Cheapest model
            self.use_ai = True
        else:
            self.client = None
            self.use_ai = False
            print("⚠️  OpenAI API key not set. Using fallback keyword extraction only.")
    
    def extract_symptoms(self, symptom_text: str) -> SimpleSymptomResponse:
        """Extract symptoms from free text and return simple JSON"""
        if not self.use_ai:
            # Use fallback extraction if no API key
            return self._fallback_extraction(symptom_text)
        
        try:
            # Create simple AI prompt for symptom extraction
            prompt = self._create_simple_prompt(symptom_text)
            
            # Call OpenAI API with optimized settings
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a medical AI specialist. Extract symptoms from patient descriptions. Always return valid JSON only. Be thorough and accurate."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=400,   # Increased for comprehensive extraction
                top_p=0.9,        # Focus on most likely tokens
                frequency_penalty=0.1,  # Slight penalty to avoid repetition
                presence_penalty=0.1    # Encourage diverse symptom detection
            )
            
            # Parse AI response
            ai_response = response.choices[0].message.content.strip()
            
            # Clean up the response (remove markdown formatting if present)
            if ai_response.startswith("```json"):
                ai_response = ai_response[7:]
            if ai_response.endswith("```"):
                ai_response = ai_response[:-3]
            ai_response = ai_response.strip()
            
            # Parse JSON with error handling
            try:
                extracted_data = json.loads(ai_response)
            except json.JSONDecodeError as e:
                print(f"⚠️  JSON parsing failed: {str(e)}. Response: {ai_response[:100]}...")
                return self._fallback_extraction(symptom_text)
            
            # Validate the extracted data
            if not self._validate_ai_response(extracted_data):
                print("⚠️  AI response validation failed. Using fallback.")
                return self._fallback_extraction(symptom_text)
            
            # Create enhanced response
            return self._create_simple_response(extracted_data)
            
        except Exception as e:
            # Fallback to keyword-based extraction
            print(f"⚠️  AI extraction failed: {str(e)}. Using fallback method.")
            return self._fallback_extraction(symptom_text)
    
    def _validate_ai_response(self, data: Dict[str, Any]) -> bool:
        """Validate AI response structure"""
        try:
            # Check required fields
            if "symptoms" not in data or "overall_severity" not in data or "urgency" not in data:
                return False
            
            # Check symptoms is a list
            if not isinstance(data["symptoms"], list):
                return False
            
            # Check each symptom has required fields
            for symptom in data["symptoms"]:
                if not isinstance(symptom, dict):
                    return False
                if "name" not in symptom or "severity" not in symptom:
                    return False
                if not isinstance(symptom["severity"], int) or not (1 <= symptom["severity"] <= 5):
                    return False
            
            # Check overall severity
            if not isinstance(data["overall_severity"], int) or not (1 <= data["overall_severity"] <= 5):
                return False
            
            # Check urgency
            if data["urgency"] not in ["low", "medium", "high", "critical"]:
                return False
            
            return True
            
        except Exception:
            return False
    
    def _create_simple_prompt(self, symptom_text: str) -> str:
        """Create comprehensive AI prompt for symptom extraction"""
        return f"""You are a medical AI specialist. Extract ALL symptoms from this patient description:

"{symptom_text}"

Return ONLY valid JSON:
{{
    "symptoms": [
        {{
            "name": "exact symptom name",
            "severity": 1-5,
            "location": "specific body location",
            "duration": "time period mentioned",
            "category": "pain/respiratory/neurological/digestive/cardiovascular/other"
        }}
    ],
    "overall_severity": 1-5,
    "urgency": "low/medium/high/critical"
}}

CRITICAL RULES:
- Extract EVERY symptom mentioned, no matter how minor
- Be medically precise: "chest pain" not "pain", "shortness of breath" not "breathing"
- Severity: 1=mild, 2=moderate, 3=significant, 4=severe, 5=critical
- Categories: pain, respiratory, neurological, digestive, cardiovascular, other
- Urgency: critical for emergencies (chest pain, stroke, severe breathing issues)
- Include duration if mentioned ("for 2 days", "since morning", "last hour")
- Include location if mentioned ("head", "chest", "abdomen", "back")

Examples:
- "I have a headache" → {{"name": "headache", "severity": 3, "location": "head", "category": "pain"}}
- "Severe chest pain for 1 hour" → {{"name": "chest pain", "severity": 5, "location": "chest", "duration": "1 hour", "category": "cardiovascular"}}"""
    
    def _create_simple_response(self, extracted_data: Dict[str, Any]) -> SimpleSymptomResponse:
        """Create enhanced response from AI data"""
        
        # Extract symptoms with categories
        symptoms = []
        categories = set()
        
        for symptom_data in extracted_data.get("symptoms", []):
            category = symptom_data.get("category", "other")
            categories.add(category)
            
            symptoms.append(SimpleSymptom(
                name=symptom_data.get("name", ""),
                severity=symptom_data.get("severity", 1),
                location=symptom_data.get("location"),
                duration=symptom_data.get("duration"),
                category=category
            ))
        
        # Determine urgency based on symptoms and severity
        urgency = self._determine_urgency(symptoms, extracted_data.get("urgency", "low"))
        
        return SimpleSymptomResponse(
            symptoms=symptoms,
            total_symptoms=len(symptoms),
            overall_severity=extracted_data.get("overall_severity", 1),
            urgency=urgency,
            categories=list(categories)
        )
    
    def _determine_urgency(self, symptoms: List[SimpleSymptom], ai_urgency: str) -> str:
        """Determine urgency level based on symptoms"""
        # Emergency symptoms that require immediate attention
        emergency_symptoms = {
            "chest pain", "heart attack", "stroke", "severe chest pain",
            "difficulty breathing", "can't breathe", "shortness of breath",
            "severe headache", "unconscious", "severe bleeding"
        }
        
        # High priority symptoms
        high_priority_symptoms = {
            "severe pain", "high fever", "severe nausea", "severe dizziness",
            "severe fatigue", "severe weakness"
        }
        
        # Check for emergency symptoms
        for symptom in symptoms:
            if any(emergency in symptom.name.lower() for emergency in emergency_symptoms):
                return "critical"
            if symptom.severity >= 5:
                return "critical"
        
        # Check for high priority symptoms
        for symptom in symptoms:
            if any(high_priority in symptom.name.lower() for high_priority in high_priority_symptoms):
                return "high"
            if symptom.severity >= 4:
                return "high"
        
        # Use AI urgency if no specific patterns found
        if ai_urgency in ["low", "medium", "high", "critical"]:
            return ai_urgency
        
        # Default based on overall severity
        max_severity = max([s.severity for s in symptoms]) if symptoms else 1
        if max_severity >= 4:
            return "high"
        elif max_severity >= 3:
            return "medium"
        else:
            return "low"
    
    def _fallback_extraction(self, symptom_text: str) -> SimpleSymptomResponse:
        """Simple fallback when AI is not available"""
        # Create a basic response based on text analysis
        text_lower = symptom_text.lower()
        
        # Simple severity detection
        if any(word in text_lower for word in ["severe", "intense", "unbearable", "excruciating", "critical"]):
            severity = 4
            urgency = "high"
        elif any(word in text_lower for word in ["moderate", "significant", "noticeable"]):
            severity = 3
            urgency = "medium"
        elif any(word in text_lower for word in ["mild", "slight", "minor"]):
            severity = 2
            urgency = "low"
        else:
            severity = 3
            urgency = "medium"
        
        # Check for emergency keywords
        if any(word in text_lower for word in ["chest pain", "heart attack", "stroke", "can't breathe", "unconscious", "severe bleeding"]):
            severity = 5
            urgency = "critical"
        
        # Create a general symptom entry
        symptoms = [SimpleSymptom(
            name="General symptoms",
            severity=severity,
            location=None,
            duration=None,
            category="other"
        )]
        
        return SimpleSymptomResponse(
            symptoms=symptoms,
            total_symptoms=1,
            overall_severity=severity,
            urgency=urgency,
            categories=["other"]
        )
