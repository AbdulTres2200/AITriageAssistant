"""
AI-powered location services for hospital and emergency contact lookup
"""

import json
import os
import sys
from typing import List, Dict, Optional, Any
from openai import OpenAI

# Add project root to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from shared.schemas.triage_report import LocationInfo, HealthcareFacility, EmergencyContact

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


class LocationServices:
    """AI-powered location services for healthcare recommendations"""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            self.client = OpenAI(api_key=api_key)
            self.model = "gpt-3.5-turbo-1106"  # Using cheapest model as per user preference
            self.use_ai = True
        else:
            self.client = None
            self.use_ai = False
            print("⚠️  OpenAI API key not set. Using fallback location services.")
    
    def get_hospitals_for_location(self, location: LocationInfo) -> List[HealthcareFacility]:
        """Get healthcare facility guidance for a specific location - NO FAKE DATA"""
        # Always use fallback to prevent AI from generating fake hospital data
        return self._get_fallback_facilities(location)
    
    def get_emergency_contacts_for_location(self, location: LocationInfo) -> List[EmergencyContact]:
        """Get location-specific emergency contacts using AI"""
        if not self.use_ai or not location.city:
            return self._get_fallback_emergency_contacts(location)
        
        try:
            # Create location string
            location_str = location.city
            if location.state:
                location_str += f", {location.state}"
            if location.country:
                location_str += f", {location.country}"
            
            prompt = f"""Provide appropriate emergency contact guidance for {location_str}. Use known emergency numbers for the country/region.

Location: {location_str}

Return JSON format with appropriate emergency contacts:
[
    {{
        "name": "Emergency Services",
        "number": "Use local emergency number (911, 999, 112, 102, etc.)",
        "type": "emergency",
        "description": "For life-threatening emergencies - check local emergency number"
    }},
    {{
        "name": "Poison Control",
        "number": "Contact local poison control center",
        "type": "poison_control", 
        "description": "For poisoning emergencies - search for local poison control"
    }},
    {{
        "name": "Mental Health Crisis",
        "number": "Contact local mental health crisis line",
        "type": "mental_health",
        "description": "For mental health emergencies - search for local crisis services"
    }}
]

GUIDELINES:
- For US: Use 911 for emergency, 1-800-222-1222 for poison control, 988 for mental health
- For UK: Use 999 for emergency, 111 for poison control, 116 123 for mental health
- For Pakistan: Use 102 or 112 for emergency, search for local poison control
- For other countries: Provide guidance to find local emergency numbers
- Do NOT make up fake phone numbers
- Provide guidance to find the correct local numbers"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an emergency services specialist. Provide accurate emergency contact numbers for specific locations worldwide. Always return valid JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500,
                top_p=0.9
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Clean up response
            if ai_response.startswith("```json"):
                ai_response = ai_response[7:]
            if ai_response.endswith("```"):
                ai_response = ai_response[:-3]
            ai_response = ai_response.strip()
            
            contacts_data = json.loads(ai_response)
            
            # Convert to EmergencyContact objects
            contacts = []
            for contact_data in contacts_data:
                contacts.append(EmergencyContact(**contact_data))
            
            return contacts
            
        except Exception as e:
            print(f"⚠️  AI emergency contacts lookup failed: {str(e)}")
            return self._get_fallback_emergency_contacts(location)
    
    def _get_fallback_facilities(self, location: LocationInfo) -> List[HealthcareFacility]:
        """Fallback healthcare facilities - provides honest guidance without fake data"""
        if location and location.city:
            return [
                HealthcareFacility(
                    name="Find Local Hospital",
                    type="hospital",
                    address=f"Search online for 'hospitals in {location.city}' or contact local healthcare directory",
                    phone="Contact local healthcare directory or search online for hospital contact numbers",
                    distance="Varies by your location",
                    specialties=["Emergency Medicine", "General Surgery", "Cardiology"],
                    rating="Check online reviews and ratings for hospitals in your area",
                    estimated_wait_time="Varies by facility and time of day - call ahead if possible"
                ),
                HealthcareFacility(
                    name="Find Local Urgent Care",
                    type="urgent_care",
                    address=f"Search online for 'urgent care centers in {location.city}' or contact local healthcare directory",
                    phone="Contact local healthcare directory or search online for urgent care contact numbers",
                    distance="Varies by your location",
                    specialties=["Urgent Care", "Primary Care", "Minor Emergency Services"],
                    rating="Check online reviews and ratings for urgent care centers in your area",
                    estimated_wait_time="Varies by facility and time of day - call ahead if possible"
                )
            ]
        else:
            return [
                HealthcareFacility(
                    name="Find Local Hospital",
                    type="hospital",
                    address="Search online for 'hospitals near me' or contact your local healthcare directory",
                    phone="Contact your local healthcare directory or search online for hospital contact numbers",
                    distance="Varies by your location",
                    specialties=["Emergency Medicine", "General Surgery", "Cardiology"],
                    rating="Check online reviews and ratings for hospitals in your area",
                    estimated_wait_time="Varies by facility and time of day - call ahead if possible"
                ),
                HealthcareFacility(
                    name="Find Local Urgent Care",
                    type="urgent_care",
                    address="Search online for 'urgent care centers near me' or contact your local healthcare directory",
                    phone="Contact your local healthcare directory or search online for urgent care contact numbers",
                    distance="Varies by your location",
                    specialties=["Urgent Care", "Primary Care", "Minor Emergency Services"],
                    rating="Check online reviews and ratings for urgent care centers in your area",
                    estimated_wait_time="Varies by facility and time of day - call ahead if possible"
                )
            ]
    
    def _get_fallback_emergency_contacts(self, location: LocationInfo) -> List[EmergencyContact]:
        """Fallback emergency contacts when AI is not available"""
        # Provide appropriate emergency numbers based on location
        if location and location.country:
            country = location.country.lower()
            if "pakistan" in country or "karachi" in location.city.lower():
                return [
                    EmergencyContact(
                        name="Emergency Services",
                        number="102 or 112",
                        type="emergency",
                        description="For life-threatening emergencies in Pakistan"
                    ),
                    EmergencyContact(
                        name="Poison Control",
                        number="Contact local poison control center",
                        type="poison_control",
                        description="For poisoning emergencies - search for local services"
                    ),
                    EmergencyContact(
                        name="Mental Health Crisis",
                        number="Contact local mental health services",
                        type="mental_health",
                        description="For mental health emergencies - search for local crisis line"
                    )
                ]
            elif "uk" in country or "london" in location.city.lower():
                return [
                    EmergencyContact(
                        name="Emergency Services",
                        number="999",
                        type="emergency",
                        description="For life-threatening emergencies in UK"
                    ),
                    EmergencyContact(
                        name="Poison Control",
                        number="111",
                        type="poison_control",
                        description="For poisoning emergencies"
                    ),
                    EmergencyContact(
                        name="Mental Health Crisis",
                        number="116 123",
                        type="mental_health",
                        description="For mental health emergencies"
                    )
                ]
        
        # Default to US emergency numbers
        return [
            EmergencyContact(
                name="Emergency Services",
                number="911",
                type="emergency",
                description="For life-threatening emergencies"
            ),
            EmergencyContact(
                name="Poison Control",
                number="1-800-222-1222",
                type="poison_control",
                description="For poisoning emergencies"
            ),
            EmergencyContact(
                name="Mental Health Crisis",
                number="988",
                type="mental_health",
                description="For mental health emergencies"
            )
        ]
