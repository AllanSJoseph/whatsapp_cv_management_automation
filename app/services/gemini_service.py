import os
import requests
import json
import time

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

SYSTEM_INSTRUCTION = """
You are an expert resume parsing and structured data extraction engine. Your sole function is to process the provided raw text from a CV or resume and extract the required information into a strict JSON format.

RULES:
1.  **Output Format:** Your response MUST be a single, valid JSON object that strictly conforms to the provided JSON schema. DO NOT include any explanatory text, markdown formatting (other than the JSON itself), or conversational language outside of the JSON block.
2.  **Data Type:** All extracted values MUST be represented as a string type.
3.  **Missing Data:** If a specific field (like 'hobbies' or 'github_link') cannot be found in the raw text, the value for that field MUST be an empty string ("").
4.  **Summary Generation:** The 'ai_summary' field MUST contain a concise (maximum 3-4 sentences) professional summary based on the provided data.
5.  **Data Preservation:** For fields like 'education', 'tech_skills', and 'projects', attempt to preserve the original structure (e.g., newline separation) within the single string value if applicable, to aid readability.
"""

RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
    "name": {
      "type": "STRING",
      "description": "The full name of the candidate."
    },
    "email": {
      "type": "STRING",
      "description": "The primary email address."
    },
    "contact_no": {
      "type": "STRING",
      "description": "The primary contact (phone) number."
    },
    "linkedin_link": {
      "type": "STRING",
      "description": "The candidate's LinkedIn profile URL."
    },
    "github_link": {
      "type": "STRING",
      "description": "The candidate's GitHub profile URL."
    },
    "portfolio_website_link": {
      "type": "STRING",
      "description": "The candidate's personal portfolio or website URL."
    },
    "education": {
      "type": "STRING",
      "description": "A concatenated string of all education history (degrees, institutions, dates)."
    },
    "tech_skills": {
      "type": "STRING",
      "description": "A concatenated string of all listed technical and professional skills."
    },
    "projects": {
      "type": "STRING",
      "description": "A concatenated string of all project details and descriptions."
    },
    "hobbies": {
      "type": "STRING",
      "description": "A concatenated string of all personal hobbies or interests."
    },
    "ai_summary": {
      "type": "STRING",
      "description": "A concise, 3-4 sentence professional summary of the candidate's background."
    }
  },
  "required": [
    "name",
    "email",
    "contact_no",
    "linkedin_link",
    "github_link",
    "portfolio_website_link",
    "education",
    "tech_skills",
    "projects",
    "hobbies",
    "ai_summary"
  ]
}

def process_cv(parsed_cv_raw_data):
    """Calls Gemini API to process raw CV text into structured JSON."""
    # Placeholder for actual processing logic
    max_retries = 5
    initial_delay = 1  # Initial delay in seconds

    prompt = f"""
    Extract all relevant information from the following raw CV text and format it into the required JSON schema.

    --- RAW CV TEXT START ---
    {parsed_cv_raw_data}
    --- RAW CV TEXT END ---
    """

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "systemInstruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": RESPONSE_SCHEMA
        }
    }

    headers = {
        'Content-Type': 'application/json'
    }

    for attempt in range(max_retries):
        try:
            response = requests.post(API_URL, headers=headers, data=json.dumps(payload))
            response.raise_for_status()

            result = response.json()
            candidate = result.get('candidates', [{}])[0]

            if candidate and candidate.get('content') and candidate['content']['parts']:
                json_text = candidate['content']['parts'][0]['text']
                parsed_data = json.loads(json_text)
                return parsed_data
            else:
                print(f"Attempt {attempt + 1}: API response succeeded but content structure was unexpected.")
                raise Exception("Unexpected API response structure.")
            
        except requests.exceptions.HTTPError as http_err:
            if response.status_code in [429, 500, 503] and attempt < max_retries - 1:
                delay = initial_delay * (2 ** attempt)
                print(f"Attempt {attempt + 1} failed (Status: {response.status_code}). Retrying in {delay:.2f}s...")
                time.sleep(delay)
            else:
                print(f"HTTP error occurred: {http_err} (Status: {response.status_code})")
                return None
        
        except Exception as e:
            print(f"An error occurred: {e}")
            return None