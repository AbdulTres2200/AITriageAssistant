"""
AI-powered comprehensive triage report generator
"""

import json
import time
import os
import re
import sys
from typing import Dict, Any, List, Optional
from datetime import datetime
from openai import OpenAI

# Add project root to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from shared.schemas.triage_report import (
    TriageReport, LocationInfo, EmergencyContact, HealthcareFacility,
    HomeRemedy, MedicationSuggestion, CareInstructions
)
from core.services.location_services import LocationServices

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

load_env_local()


class TriageReportGenerator:
    """AI-powered triage report generator with location awareness"""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            self.client = OpenAI(api_key=api_key)
            self.model = "gpt-3.5-turbo-1106"
            self.use_ai = True
        else:
            self.client = None
            self.use_ai = False
            print("⚠️  OpenAI API key not set. Using basic triage report only.")
        
        # Initialize location services
        self.location_services = LocationServices()
    
    def generate_triage_report(
        self, 
        original_symptoms: str, 
        extracted_symptoms: List[Dict[str, Any]],
        user_ip: Optional[str] = None
    ) -> TriageReport:
        """Generate comprehensive triage report"""
        start_time = time.time()
        
        try:
            if self.use_ai:
                return self._generate_ai_triage_report(original_symptoms, extracted_symptoms, user_ip, start_time)
            else:
                # Extract location from text for basic report too
                location = self._extract_location_from_text(original_symptoms)
                return self._generate_basic_triage_report(original_symptoms, extracted_symptoms, start_time, location)
        except Exception as e:
            print(f"⚠️  Triage report generation failed: {str(e)}")
            # Extract location from text for fallback report too
            location = self._extract_location_from_text(original_symptoms)
            return self._generate_basic_triage_report(original_symptoms, extracted_symptoms, start_time, location)
    
    def _generate_ai_triage_report(
        self, 
        original_symptoms: str, 
        extracted_symptoms: List[Dict[str, Any]],
        user_ip: Optional[str],
        start_time: float
    ) -> TriageReport:
        """Generate AI-powered comprehensive triage report"""
        
        # Extract location from text first
        location = self._extract_location_from_text(original_symptoms)
        
        # Create comprehensive AI prompt
        prompt = self._create_triage_prompt(original_symptoms, extracted_symptoms, location)
        
        # Call OpenAI API
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a medical AI specialist that creates comprehensive triage reports. Provide detailed, actionable medical advice with location-specific recommendations. Always return valid JSON. CRITICAL: When a location is provided (like 'New York City'), use that location in healthcare facility names and addresses. When no location is provided, use generic guidance like 'Contact your local healthcare directory'."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=1500,  # Larger for comprehensive reports
            top_p=0.9,
            frequency_penalty=0.1,
            presence_penalty=0.1
        )
        
        # Parse AI response
        ai_response = response.choices[0].message.content.strip()
        
        # Clean up response
        if ai_response.startswith("```json"):
            ai_response = ai_response[7:]
        if ai_response.endswith("```"):
            ai_response = ai_response[:-3]
        ai_response = ai_response.strip()
        
        try:
            report_data = json.loads(ai_response)
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON parsing failed: {str(e)}")
            return self._generate_basic_triage_report(original_symptoms, extracted_symptoms, start_time, location)
        
        # Get location-specific healthcare facilities and emergency contacts
        if location and location.city:
            print(f"🔍 Getting location-specific facilities for: {location.city}")
            # Get real hospitals and healthcare facilities for the location
            healthcare_facilities = self.location_services.get_hospitals_for_location(location)
            report_data["healthcare_facilities"] = [facility.dict() for facility in healthcare_facilities]
            
            # Get location-specific emergency contacts
            emergency_contacts = self.location_services.get_emergency_contacts_for_location(location)
            report_data["emergency_contacts"] = [contact.dict() for contact in emergency_contacts]
        elif "healthcare_facilities" in report_data:
            print(f"🔍 Cleaning healthcare facilities without location")
            report_data["healthcare_facilities"] = self._clean_healthcare_facilities(report_data["healthcare_facilities"], None)
        
        # Create comprehensive report
        processing_time = int((time.time() - start_time) * 1000)
        
        return TriageReport(
            case_id=f"TRIAGE-{int(time.time())}",
            timestamp=datetime.now(),
            original_symptoms=original_symptoms,
            extracted_symptoms=extracted_symptoms,
            location=location,
            priority_level=report_data.get("priority_level", "medium"),
            urgency_score=report_data.get("urgency_score", 5),
            estimated_severity=report_data.get("estimated_severity", "moderate"),
            potential_conditions=report_data.get("potential_conditions", []),
            care_instructions=CareInstructions(**report_data.get("care_instructions", {})),
            home_remedies=[HomeRemedy(**remedy) for remedy in report_data.get("home_remedies", [])],
            medication_suggestions=[MedicationSuggestion(**med) for med in report_data.get("medication_suggestions", [])],
            emergency_contacts=[EmergencyContact(**contact) for contact in report_data.get("emergency_contacts", [])],
            healthcare_facilities=[HealthcareFacility(**facility) for facility in report_data.get("healthcare_facilities", [])],
            red_flags=report_data.get("red_flags", []),
            comfort_measures=report_data.get("comfort_measures", []),
            prevention_tips=report_data.get("prevention_tips", []),
            ai_confidence=report_data.get("ai_confidence", 0.8),
            processing_time_ms=processing_time,
            ai_model_used=self.model
        )
    
    def _create_triage_prompt(self, original_symptoms: str, extracted_symptoms: List[Dict], location: Optional[LocationInfo]) -> str:
        """Create comprehensive triage prompt"""
        location_text = ""
        if location and location.city:
            location_text = f"Patient location: {location.city}, {location.state or ''}, {location.country or ''}"
        
        return f"""Create a comprehensive triage report for this patient:

ORIGINAL SYMPTOMS: "{original_symptoms}"
{location_text}

EXTRACTED SYMPTOMS: {json.dumps(extracted_symptoms, indent=2)}

Generate a detailed triage report with the following JSON structure. IMPORTANT: Do not use placeholder text like "[Insert...]" - always provide meaningful, actionable guidance.

CRITICAL INSTRUCTION FOR HEALTHCARE FACILITIES: 
- If a specific location is provided above (like "New York City", "Los Angeles", etc.), suggest real hospitals/clinics in that area with actual names and addresses
- If no specific location is mentioned, use EXACTLY the healthcare facility structure shown below
- Do NOT make up fake addresses, phone numbers, or specific facility names
- For location-specific facilities: Use real facility names and addresses in the mentioned location
- For generic facilities: Use generic guidance like "Contact your local healthcare directory" for addresses and phone numbers
- Use "Varies by your location" for distance and wait times when no specific location is provided
- IMPORTANT: If you see "Patient location: [CITY NAME]" above, include that city name in the healthcare facility names and addresses

{{
    "priority_level": "low/medium/high/critical",
    "urgency_score": 1-10,
    "estimated_severity": "mild/moderate/severe/critical",
    "potential_conditions": ["possible medical conditions"],
    "care_instructions": {{
        "immediate_actions": ["actions to take now"],
        "home_care": ["home care instructions"],
        "monitoring": ["what to monitor"],
        "when_to_seek_help": ["when to get medical help"],
        "follow_up": ["follow-up care"],
        "restrictions": ["activity restrictions"]
    }},
    "home_remedies": [
        {{
            "name": "remedy name",
            "description": "how to apply",
            "duration": "how long to use",
            "frequency": "how often",
            "warnings": ["precautions"]
        }}
    ],
    "medication_suggestions": [
        {{
            "name": "medication name",
            "type": "otc/prescription/natural",
            "dosage": "recommended dosage",
            "duration": "how long to take",
            "warnings": ["side effects"],
            "requires_prescription": true/false
        }}
    ],
    "emergency_contacts": [
        {{
            "name": "contact name",
            "number": "phone number",
            "type": "emergency/ambulance/poison_control",
            "description": "when to use"
        }}
    ],
    "healthcare_facilities": [
        {{
            "name": "Local Urgent Care Center",
            "type": "urgent_care",
            "address": "Contact your local healthcare directory or search online for nearest urgent care",
            "phone": "Contact your local healthcare directory", 
            "distance": "Varies by your location",
            "specialties": ["General urgent care services"],
            "rating": "Contact your local healthcare directory for reviews",
            "estimated_wait_time": "Varies by facility and time of day"
        }},
        {{
            "name": "Local Hospital Emergency Department",
            "type": "hospital",
            "address": "Contact your local healthcare directory or search online for nearest hospital",
            "phone": "Contact your local healthcare directory",
            "distance": "Varies by your location", 
            "specialties": ["Emergency medical services"],
            "rating": "Contact your local healthcare directory for reviews",
            "estimated_wait_time": "Varies by facility and time of day"
        }}
    ],
    "red_flags": ["warning signs to watch for"],
    "comfort_measures": ["pain relief and comfort"],
    "prevention_tips": ["prevention advice"],
    "ai_confidence": 0.0-1.0
}}

GUIDELINES:
- Be specific and actionable
- Include location-specific emergency contacts and healthcare facilities (use local emergency numbers like 911, 999, 112, etc.)
- Provide appropriate home remedies for non-urgent cases
- Flag emergency symptoms clearly
- Include practical monitoring advice
- Suggest appropriate medications (OTC when safe, consider local availability)
- Provide realistic wait times and distances
- Be conservative with medical advice
- For healthcare facilities: If a specific location is mentioned, suggest real hospitals/clinics in that area. If no location is provided, use generic guidance like "Contact your local healthcare directory" or "Find nearest urgent care center"
- NEVER use placeholder text like "[Insert Local Name]", "[Insert Address]", "[Insert Phone Number]", "[Insert Distance]", "[Insert Quality Rating]", or "[Insert Estimated Wait Time]" - always provide meaningful guidance
- NEVER make up fake addresses, phone numbers, or specific locations - use generic guidance instead
- ALWAYS use the exact healthcare facility structure provided in the example above - do not modify the names or add placeholder brackets
- For healthcare facilities without specific location, use generic names like "Local Urgent Care Center" and guidance like "Contact your local healthcare directory"
- Use appropriate emergency numbers for the country/region mentioned"""
    
    def _extract_location_from_text(self, text: str) -> Optional[LocationInfo]:
        """Extract location information from symptom text using AI"""
        if not self.use_ai:
            return self._extract_location_fallback(text)
        
        try:
            # Use AI to extract location information
            location_prompt = f"""Extract location information from this text. Return only a JSON object with city, state/province, and country if mentioned.

Text: "{text}"

Return JSON format:
{{
    "city": "city name or null",
    "state": "state/province name or null", 
    "country": "country name or null"
}}

If no location is mentioned, return:
{{
    "city": null,
    "state": null,
    "country": null
}}"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a location extraction specialist. Extract only location information from text and return valid JSON."
                    },
                    {"role": "user", "content": location_prompt}
                ],
                temperature=0.1,
                max_tokens=100,
                top_p=0.9
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Clean up response
            if ai_response.startswith("```json"):
                ai_response = ai_response[7:]
            if ai_response.endswith("```"):
                ai_response = ai_response[:-3]
            ai_response = ai_response.strip()
            
            location_data = json.loads(ai_response)
            
            # Only return location if at least city is found
            if location_data.get("city"):
                return LocationInfo(
                    city=location_data.get("city"),
                    state=location_data.get("state"),
                    country=location_data.get("country"),
                    source="text"
                )
            
        except Exception as e:
            print(f"⚠️  AI location extraction failed: {str(e)}")
        
        # Fallback to regex patterns
        return self._extract_location_fallback(text)
    
    def _extract_location_fallback(self, text: str) -> Optional[LocationInfo]:
        """Fallback location extraction using regex patterns"""
        # Common location patterns for global use
        location_patterns = [
            # "in [City]" patterns
            r"in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            # "at [City]" patterns  
            r"at\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            # "from [City]" patterns
            r"from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            # "[City] area" patterns
            r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+area",
            # "[City], [State/Country]" patterns
            r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)"
        ]
        
        for pattern in location_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    # Pattern with city, state/country
                    city, state = match
                    if len(city) > 2 and len(city) < 50:
                        return LocationInfo(
                            city=city.strip(),
                            state=state.strip() if state else None,
                            source="text"
                        )
                else:
                    # Single city pattern
                    location_text = match.strip()
                    if len(location_text) > 2 and len(location_text) < 50:
                        return LocationInfo(
                            city=location_text,
                            source="text"
                        )
        
        return None
    
    def _clean_healthcare_facilities(self, facilities: List[Dict], location: Optional[LocationInfo] = None) -> List[Dict]:
        """Clean up healthcare facilities to remove placeholder text and fake data"""
        cleaned_facilities = []
        
        for facility in facilities:
            # Check if this looks like placeholder or fake data
            name = facility.get("name", "")
            address = facility.get("address", "")
            phone = facility.get("phone", "")
            
            print(f"🔍 Checking facility: {name} - {address}")
            
            # If it contains placeholder text or looks fake, replace with appropriate guidance
            if ("[Insert" in name or "[Insert" in address or "[Insert" in phone or
                "[CITY NAME]" in name or "[CITY NAME]" in address or "[Hospital Address]" in address or
                "[ZIP CODE]" in address or "[Hospital Phone Number]" in phone or
                "123 Main St" in address or "Anytown" in address or "YYY-YYY-YYYY" in phone or
                "(123) 456-7890" in phone or "(555) 123-4567" in phone or
                "nearest urgent care center in [CITY NAME]" in address or
                "nearest hospital in [CITY NAME]" in address):
                
                print(f"🔍 Detected fake/placeholder data, replacing with location-specific guidance")
                
                # If we have location information, provide location-specific guidance
                if location and location.city:
                    cleaned_facility = {
                        "name": f"Local Urgent Care Center in {location.city}" if facility.get("type") == "urgent_care" else f"Local Hospital Emergency Department in {location.city}",
                        "type": facility.get("type", "urgent_care"),
                        "address": f"Search online for urgent care centers in {location.city}" if facility.get("type") == "urgent_care" else f"Search online for hospitals in {location.city}",
                        "phone": f"Contact {location.city} healthcare directory",
                        "distance": f"Varies by your location in {location.city}",
                        "specialties": ["General medical services"],
                        "rating": f"Check online reviews for {location.city} facilities",
                        "estimated_wait_time": "Varies by facility and time of day"
                    }
                else:
                    # Generic guidance when no location
                    cleaned_facility = {
                        "name": "Local Urgent Care Center" if facility.get("type") == "urgent_care" else "Local Hospital Emergency Department",
                        "type": facility.get("type", "urgent_care"),
                        "address": "Contact your local healthcare directory or search online for nearest facility",
                        "phone": "Contact your local healthcare directory",
                        "distance": "Varies by your location",
                        "specialties": ["General medical services"],
                        "rating": "Contact your local healthcare directory for reviews",
                        "estimated_wait_time": "Varies by facility and time of day"
                    }
                cleaned_facilities.append(cleaned_facility)
            else:
                # Keep the original if it looks legitimate
                print(f"🔍 Keeping original facility as it looks legitimate")
                cleaned_facilities.append(facility)
        
        # If no facilities or all were fake, add default ones
        if not cleaned_facilities:
            if location and location.city:
                cleaned_facilities = [
                    {
                        "name": f"Local Urgent Care Center in {location.city}",
                        "type": "urgent_care",
                        "address": f"Search online for urgent care centers in {location.city}",
                        "phone": f"Contact {location.city} healthcare directory",
                        "distance": f"Varies by your location in {location.city}",
                        "specialties": ["General urgent care services"],
                        "rating": f"Check online reviews for {location.city} facilities",
                        "estimated_wait_time": "Varies by facility and time of day"
                    },
                    {
                        "name": f"Local Hospital Emergency Department in {location.city}",
                        "type": "hospital",
                        "address": f"Search online for hospitals in {location.city}",
                        "phone": f"Contact {location.city} healthcare directory",
                        "distance": f"Varies by your location in {location.city}",
                        "specialties": ["Emergency medical services"],
                        "rating": f"Check online reviews for {location.city} facilities",
                        "estimated_wait_time": "Varies by facility and time of day"
                    }
                ]
            else:
                cleaned_facilities = [
                    {
                        "name": "Local Urgent Care Center",
                        "type": "urgent_care",
                        "address": "Contact your local healthcare directory or search online for nearest urgent care",
                        "phone": "Contact your local healthcare directory",
                        "distance": "Varies by your location",
                        "specialties": ["General urgent care services"],
                        "rating": "Contact your local healthcare directory for reviews",
                        "estimated_wait_time": "Varies by facility and time of day"
                    },
                    {
                        "name": "Local Hospital Emergency Department",
                        "type": "hospital",
                        "address": "Contact your local healthcare directory or search online for nearest hospital",
                        "phone": "Contact your local healthcare directory",
                        "distance": "Varies by your location",
                        "specialties": ["Emergency medical services"],
                        "rating": "Contact your local healthcare directory for reviews",
                        "estimated_wait_time": "Varies by facility and time of day"
                    }
                ]
        
        return cleaned_facilities
    
    def _get_default_location_facilities(self, location: LocationInfo) -> List[Dict]:
        """Get default location-specific healthcare facilities"""
        return [
            {
                "name": f"Local Urgent Care Center in {location.city}",
                "type": "urgent_care",
                "address": f"Search online for urgent care centers in {location.city}",
                "phone": f"Contact {location.city} healthcare directory",
                "distance": f"Varies by your location in {location.city}",
                "specialties": ["General urgent care services"],
                "rating": f"Check online reviews for {location.city} facilities",
                "estimated_wait_time": "Varies by facility and time of day"
            },
            {
                "name": f"Local Hospital Emergency Department in {location.city}",
                "type": "hospital",
                "address": f"Search online for hospitals in {location.city}",
                "phone": f"Contact {location.city} healthcare directory",
                "distance": f"Varies by your location in {location.city}",
                "specialties": ["Emergency medical services"],
                "rating": f"Check online reviews for {location.city} facilities",
                "estimated_wait_time": "Varies by facility and time of day"
            }
        ]
    
    def _generate_basic_triage_report(
        self, 
        original_symptoms: str, 
        extracted_symptoms: List[Dict[str, Any]],
        start_time: float,
        location: Optional[LocationInfo] = None
    ) -> TriageReport:
        """Generate basic triage report without AI"""
        processing_time = int((time.time() - start_time) * 1000)
        
        # Determine priority based on extracted symptoms
        max_severity = max([s.get("severity", 1) for s in extracted_symptoms]) if extracted_symptoms else 1
        urgency_score = max_severity * 2
        
        if max_severity >= 5:
            priority = "critical"
            urgency_score = 10
        elif max_severity >= 4:
            priority = "high"
            urgency_score = 8
        elif max_severity >= 3:
            priority = "medium"
            urgency_score = 6
        else:
            priority = "low"
            urgency_score = 4
        
        # Get location-specific facilities and contacts if location is available
        healthcare_facilities = []
        emergency_contacts = []
        
        if location and location.city:
            healthcare_facilities = self.location_services.get_hospitals_for_location(location)
            emergency_contacts = self.location_services.get_emergency_contacts_for_location(location)
        else:
            # Fallback facilities and contacts
            healthcare_facilities = [
                HealthcareFacility(
                    name="Local Urgent Care Center",
                    type="urgent_care",
                    address="Contact your local healthcare directory or search online",
                    phone="Contact your local healthcare directory",
                    distance="Varies by location",
                    specialties=["General urgent care services"],
                    rating="Contact your local healthcare directory",
                    estimated_wait_time="Varies by facility and time of day"
                ),
                HealthcareFacility(
                    name="Local Hospital Emergency Department",
                    type="hospital",
                    address="Contact your local healthcare directory or search online",
                    phone="Contact your local healthcare directory", 
                    distance="Varies by location",
                    specialties=["Emergency medical services"],
                    rating="Contact your local healthcare directory",
                    estimated_wait_time="Varies by facility and time of day"
                )
            ]
            emergency_contacts = [
                EmergencyContact(
                    name="Emergency Services",
                    number="911",
                    type="emergency",
                    description="For life-threatening emergencies"
                )
            ]
        
        return TriageReport(
            case_id=f"TRIAGE-{int(time.time())}",
            timestamp=datetime.now(),
            original_symptoms=original_symptoms,
            extracted_symptoms=extracted_symptoms,
            location=location,
            priority_level=priority,
            urgency_score=urgency_score,
            estimated_severity="moderate" if max_severity >= 3 else "mild",
            potential_conditions=["General medical condition"],
            care_instructions=CareInstructions(
                immediate_actions=["Monitor symptoms closely", "Rest and stay hydrated"],
                home_care=["Apply cold compress if needed", "Stay in comfortable position"],
                monitoring=["Watch for symptom changes", "Check temperature if fever present"],
                when_to_seek_help=["If symptoms worsen", "If new symptoms appear", "If symptoms persist for more than 24 hours"],
                follow_up=["Schedule doctor visit if needed"],
                restrictions=["Avoid strenuous activity"]
            ),
            home_remedies=[
                HomeRemedy(
                    name="Rest and hydration",
                    description="Get adequate rest and drink plenty of fluids",
                    duration="Until symptoms improve",
                    frequency="Continuous",
                    warnings=["Seek medical help if symptoms worsen"]
                )
            ],
            medication_suggestions=[
                MedicationSuggestion(
                    name="Over-the-counter pain relief",
                    type="otc",
                    dosage="As directed on package",
                    duration="As needed",
                    warnings=["Follow package instructions", "Don't exceed recommended dose"],
                    requires_prescription=False
                )
            ],
            emergency_contacts=emergency_contacts,
            healthcare_facilities=healthcare_facilities,
            red_flags=["Symptoms getting worse", "Difficulty breathing", "Severe pain"],
            comfort_measures=["Rest", "Stay hydrated", "Apply cold/warm compress"],
            prevention_tips=["Maintain good hygiene", "Get adequate rest", "Stay hydrated"],
            ai_confidence=0.6,
            processing_time_ms=processing_time,
            ai_model_used="fallback"
        )
