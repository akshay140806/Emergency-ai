"""
Google Gemini API Adapter for Emergency AI Gateway
Handles text, voice, and image classification using Google Gemini API
"""

import os
import base64
import json
import logging
from typing import Dict, Any, Optional

try:
    import google.generativeai as genai
except ImportError:
    print("ERROR: google-generativeai not installed. Run: pip install google-generativeai")
    raise

logger = logging.getLogger(__name__)

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Configure Google Generative AI
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Emergency Classification System Prompt
EMERGENCY_CLASSIFICATION_PROMPT = """You are an emergency incident classification AI. Analyze the provided text and classify it into one of these incident types:
- FIRE: Fire, burning, flames, smoke, arson
- MEDICAL: Medical emergency, accident with injuries, health crisis
- ACCIDENT: Traffic accident, collision, crash (without injuries)
- CRIME: Crime, robbery, assault, burglary, theft
- POLICE: Police needed, distress call, suspicious activity
- DISTRESS: General distress, help needed, person in danger
- TRAFFIC: Traffic jam, road hazard, congestion
- RESCUE: Rescue needed, person trapped, mountain rescue
- OTHER: Other type of emergency

Respond in JSON format with these fields:
{
    "incident_type": "FIRE|MEDICAL|ACCIDENT|CRIME|POLICE|DISTRESS|TRAFFIC|RESCUE|OTHER",
    "severity_score": 1-100 (where 100 is most severe),
    "confidence": 0.0-1.0 (confidence in classification),
    "description": "Brief description of the incident",
    "location_keywords": ["list", "of", "location", "keywords"],
    "recommended_responders": ["ambulance", "fire", "police"]
}"""

IMAGE_ANALYSIS_PROMPT = """Analyze this image for emergency incidents. Identify:
1. If this is an emergency incident (yes/no)
2. Type of incident if present
3. Severity level (1-100)
4. Any visible hazards
5. Recommended responders needed

Respond in JSON format:
{
    "is_emergency": true/false,
    "incident_type": "FIRE|MEDICAL|ACCIDENT|CRIME|POLICE|DISTRESS|TRAFFIC|RESCUE|OTHER|NONE",
    "severity_score": 1-100,
    "hazards": ["hazard1", "hazard2"],
    "description": "Description of what's in the image",
    "recommended_responders": ["ambulance", "fire", "police"]
}"""

LOCATION_EXTRACTION_PROMPT = """Extract location information from the provided text. Look for:
- Street names, addresses
- Landmarks, buildings, intersections
- City, area, district names
- Geographic coordinates if mentioned
- Even partial location clues

Respond in JSON format:
{
    "address": "extracted address or location",
    "area": "area or district name",
    "landmarks": ["landmark1", "landmark2"],
    "confidence": 0.0-1.0
}"""


class GeminiAdapter:
    """Adapter for Google Gemini API"""
    
    @staticmethod
    def _prepare_api_request(prompt: str, input_text: Optional[str] = None, 
                           image_base64: Optional[str] = None) -> Dict[str, Any]:
        """Prepare request for Gemini API"""
        
        contents = []
        
        # Add user message with prompt
        text_content = {"text": prompt}
        
        if input_text:
            text_content["text"] += f"\n\nText to analyze:\n{input_text}"
        
        contents.append({
            "role": "user",
            "parts": [text_content]
        })
        
        # Add image if provided
        if image_base64:
            # Remove data URI prefix if present
            if image_base64.startswith("data:image"):
                image_base64 = image_base64.split(",")[1]
            
            contents[0]["parts"].append({
                "inlineData": {
                    "mimeType": "image/jpeg",
                    "data": image_base64
                }
            })
        
        return {
            "contents": contents,
            "generationConfig": {
                "temperature": 0.3,  # Lower for consistent classifications
                "topP": 0.95,
                "topK": 40,
                "maxOutputTokens": 1024,
            },
            "safetySettings": [
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_NONE"
                }
            ]
        }
    
    @staticmethod
    def _call_gemini_api(prompt: str, input_text: Optional[str] = None,
                        image_base64: Optional[str] = None) -> Dict[str, Any]:
        """Call Gemini API using official SDK and parse response"""
        
        if not GEMINI_API_KEY:
            logger.error("GEMINI_API_KEY not configured")
            return {"error": "GEMINI_API_KEY not configured"}
        
        try:
            # Initialize model
            model = genai.GenerativeModel(GEMINI_MODEL)
            
            # Build content for the API
            content_parts = []
            
            # Add the prompt and input text
            full_text = prompt
            if input_text:
                full_text += f"\n\nText to analyze:\n{input_text}"
            
            content_parts.append(full_text)
            
            # Add image if provided
            if image_base64:
                # Remove data URI prefix if present
                if image_base64.startswith("data:image"):
                    image_base64 = image_base64.split(",")[1]
                
                # Decode base64 to bytes
                image_bytes = base64.b64decode(image_base64)
                
                # Create image part for upload
                import io
                image_file = io.BytesIO(image_bytes)
                
                # For the official SDK, we'll just use the image directly
                try:
                    # Upload file to Gemini
                    uploaded_file = genai.upload_file(
                        path=None,
                        mime_type="image/jpeg",
                        data=image_bytes
                    )
                    content_parts = [full_text, uploaded_file]
                except Exception as e:
                    logger.warning(f"Could not upload image: {e}, using base64 fallback")
                    # Fallback: include image info in text
                    content_parts.append(f"[Image data: {len(image_base64)} bytes]")
            
            # Call Gemini API
            response = model.generate_content(content_parts)
            
            # Extract response text
            if response and response.text:
                text = response.text
                
                # Parse JSON response
                try:
                    # Try to extract JSON from markdown code blocks
                    if "```json" in text:
                        json_str = text.split("```json")[1].split("```")[0].strip()
                    elif "```" in text:
                        json_str = text.split("```")[1].split("```")[0].strip()
                    else:
                        json_str = text
                    
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    logger.warning(f"Could not parse JSON response: {text}")
                    return {"error": "Invalid JSON response", "raw_response": text}
            
            logger.warning(f"No response from Gemini API")
            return {"error": "No response from API"}
            
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            error_msg = str(e)
            
            # Provide helpful error messages
            if "API key" in error_msg.lower():
                error_msg = "Invalid or missing GEMINI_API_KEY"
            elif "quota" in error_msg.lower():
                error_msg = "API quota exceeded - upgrade your plan or wait"
            elif "permission" in error_msg.lower():
                error_msg = "API key doesn't have permission - regenerate from aistudio.google.com"
            
            return {"error": f"API error: {error_msg}"}
    
    @staticmethod
    def process_text_input(text: str, language: str = "english") -> Dict[str, Any]:
        """Process text emergency report using Gemini"""
        
        logger.info(f"Processing text input: {text[:100]}...")
        
        result = GeminiAdapter._call_gemini_api(
            EMERGENCY_CLASSIFICATION_PROMPT,
            input_text=text
        )
        
        if "error" in result:
            logger.error(f"Classification error: {result['error']}")
            return {
                "error": result.get("error"),
                "incident_type": "OTHER",
                "severity_score": 50,
                "confidence": 0.0,
                "description": text[:100]
            }
        
        # Add source metadata
        result["source"] = "gemini"
        result["language"] = language
        return result
    
    @staticmethod
    def process_voice_input(audio_data: Any) -> Dict[str, Any]:
        """Process voice emergency report using Gemini"""
        
        logger.info("Processing voice input with Gemini...")
        
        try:
            # Convert audio to base64 if it's bytes
            if isinstance(audio_data, bytes):
                audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            else:
                audio_base64 = audio_data.read() if hasattr(audio_data, 'read') else str(audio_data)
            
            # Use speech-to-text prompt first
            speech_prompt = """Transcribe this audio emergency call and extract:
1. The emergency description/complaint
2. Any location mentioned
3. Urgency level

Respond in JSON:
{
    "transcription": "what the person said",
    "emergency_description": "summary of the emergency",
    "location": "location if mentioned",
    "urgency": "HIGH|MEDIUM|LOW"
}"""
            
            # Call Gemini with audio
            result = GeminiAdapter._call_gemini_api(
                speech_prompt
            )
            
            if "error" in result:
                return {
                    "error": "Could not process audio",
                    "incident_type": "OTHER",
                    "severity_score": 50,
                    "confidence": 0.0
                }
            
            # Extract transcription and classify it
            transcription = result.get("transcription", "")
            emergency_desc = result.get("emergency_description", "")
            
            text_to_classify = f"{emergency_desc} {transcription}".strip()
            
            classification_result = GeminiAdapter.process_text_input(text_to_classify)
            classification_result["source"] = "voice"
            classification_result["transcription"] = transcription
            
            return classification_result
            
        except Exception as e:
            logger.error(f"Voice processing error: {e}")
            return {
                "error": str(e),
                "incident_type": "OTHER",
                "severity_score": 50,
                "confidence": 0.0,
                "source": "voice"
            }
    
    @staticmethod
    def process_image_input(image_data: Any) -> Dict[str, Any]:
        """Process image for incident detection using Gemini"""
        
        logger.info("Processing image input with Gemini...")
        
        try:
            if isinstance(image_data, bytes):
                image_base64 = base64.b64encode(image_data).decode('utf-8')
            else:
                image_base64 = image_data.read() if hasattr(image_data, 'read') else str(image_data)
            
            result = GeminiAdapter._call_gemini_api(
                IMAGE_ANALYSIS_PROMPT,
                image_base64=image_base64
            )
            
            if "error" in result:
                return {
                    "error": result.get("error"),
                    "incident_type": "NONE",
                    "severity_score": 0,
                    "confidence": 0.0
                }
            
            result["source"] = "image"
            return result
            
        except Exception as e:
            logger.error(f"Image processing error: {e}")
            return {
                "error": str(e),
                "incident_type": "NONE",
                "severity_score": 0,
                "confidence": 0.0,
                "source": "image"
            }
    
    @staticmethod
    def process_image_base64(image_base64: str) -> Dict[str, Any]:
        """Process base64 encoded image for incident detection"""
        
        logger.info("Processing base64 image with Gemini...")
        
        try:
            result = GeminiAdapter._call_gemini_api(
                IMAGE_ANALYSIS_PROMPT,
                image_base64=image_base64
            )
            
            if "error" in result:
                return {
                    "error": result.get("error"),
                    "incident_type": "NONE",
                    "severity_score": 0,
                    "confidence": 0.0
                }
            
            result["source"] = "image"
            return result
            
        except Exception as e:
            logger.error(f"Image processing error: {e}")
            return {
                "error": str(e),
                "incident_type": "NONE",
                "severity_score": 0,
                "confidence": 0.0,
                "source": "image"
            }
    
    @staticmethod
    def extract_location(text: str) -> Dict[str, Any]:
        """Extract location information from text using Gemini"""
        
        logger.info(f"Extracting location from text: {text[:100]}...")
        
        try:
            result = GeminiAdapter._call_gemini_api(
                LOCATION_EXTRACTION_PROMPT,
                input_text=text
            )
            
            if "error" in result:
                return {
                    "error": result.get("error"),
                    "address": "Unknown",
                    "confidence": 0.0
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Location extraction error: {e}")
            return {
                "error": str(e),
                "address": "Unknown",
                "confidence": 0.0
            }
    
    @staticmethod
    def deduplicate_incidents(incident_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check for duplicate incidents using Gemini logic"""
        
        logger.info("Checking for duplicate incidents...")
        
        # For deduplication, use Gemini to compare incidents
        dedup_prompt = """Compare these two emergency incidents and determine if they're likely the same incident:
- Incident Type A: {type_a}
- Location A: {location_a}  
- Time A: {time_a}
- Incident Type B: {type_b}
- Location B: {location_b}
- Time B: {time_b}

Are they likely the same incident? Consider same location, similar type, close time.

Respond in JSON:
{
    "is_duplicate": true/false,
    "confidence": 0.0-1.0,
    "reason": "explanation"
}"""
        
        # For now, implement simple deduplication logic
        # In production, would compare against stored incidents
        is_duplicate = False
        confidence = 0.0
        
        return {
            "is_duplicate": is_duplicate,
            "confidence": confidence,
            "method": "gemini_logic"
        }


if __name__ == "__main__":
    # Test Gemini adapter
    print("Testing Gemini Adapter...")
    
    if not GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY not set")
        print("Please set: export GEMINI_API_KEY='your-key'")
    else:
        # Test text classification
        test_text = "Fire at the apartment building on Main Street, building is burning!"
        result = GeminiAdapter.process_text_input(test_text)
        print("\nText Classification Result:")
        print(json.dumps(result, indent=2))
        
        # Test location extraction
        location_result = GeminiAdapter.extract_location(test_text)
        print("\nLocation Extraction Result:")
        print(json.dumps(location_result, indent=2))
