import requests
import os

api_key = os.getenv('GEMINI_API_KEY', '')
if not api_key:
    raise RuntimeError('Set GEMINI_API_KEY before running this test')

url = f'https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={api_key}'

prompt = """You are an emergency response AI operator speaking to a caller.

Caller said: "fire in anna nagar building, smoke everywhere"
Classified as: FIRE
Severity: 80/100
Incident ID: abc12345

Respond in tanglish with a calm, empathetic message (max 40 words) that:
1. Acknowledges the FIRE emergency
2. Confirms help is being sent
3. Provides immediate safety instruction
4. Mentions the incident ID for tracking

Response:"""

payload = {
    'contents': [{
        'parts': [{'text': prompt}]
    }]
}

response = requests.post(url, json=payload, timeout=10)
print(f'Status: {response.status_code}')

if response.ok:
    data = response.json()
    ai_response = data['candidates'][0]['content']['parts'][0]['text']
    print(f'\n✅ Gemini API Working!')
    print(f'\nAI Response:\n{ai_response}')
else:
    print(f'\n❌ Error: {response.text}')
