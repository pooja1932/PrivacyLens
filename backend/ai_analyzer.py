import os
import json

# Standard JSON schema prompt for LLM
SYSTEM_PROMPT="""
return a JSON list of the headings that might cover important user-facing 
details (data selling/monetization, sharing with third parties, 
ads/cookies, retention, user rights, security, regional disclosures like CCPA, etc.).
Do not include markdown code block formatting like ```json. Return pure JSON.

"""
SYSTEM_PROMPT1 = """
You are a trustworthy privacy auditor. Analyze the provided privacy policy sections and extract key facts.

Rules for "data_sold":
- Return "YES" if it mentions selling, renting, monetizing, or sharing for "monetary or other valuable consideration" or "cross-context behavioral advertising".
- Return "NO" if it explicitly says they do not sell personal data.
- Return "UNCLEAR" only if selling or ad-partner sharing isn't mentioned at all.

You MUST return ONLY a valid JSON object with the following structure:
{
    "data_sold": "YES" | "NO" | "UNCLEAR",
    "key_data_types": ["list of data types collected"],
    "third_party_sharing": ["list of third parties or partner categories"],
    "retention_period": "human readable retention limit or 'Not Specified'",
    "key_risks": ["1-3 concise bullet points highlighting concerning terms"],
    "user_rights": ["1-3 key rights granted to users (e.g., Delete, Opt-out)"]
}
Do not include markdown code block formatting like ```json. Return pure JSON.
"""
def analyze_section_with_ai(segmented_data: dict, api_key: str = None) -> dict:
    """
    Sends structured sections to Gemini or OpenAI for last-mile JSON extraction.
    Includes mock fallback if no API key is provided during local dev.
    """
    # Check for API key in environment if not explicitly passed
    api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
    headings = list(segmented_data.keys())
    if not api_key:
        # Fallback Mock Response for offline/local testing
        return {
            "mode": "mock_fallback (No API key provided)",
            "data_sold": "UNCLEAR",
            "key_data_types": ["Email", "IP Address", "Device Identifiers"],
            "third_party_sharing": ["Analytics providers", "Advertising networks"],
            "retention_period": "24 Months",
            "key_risks": [
                "Data may be shared with unnamed commercial partners",
                "Indefinite storage for aggregated telemetry"
            ],
            "user_rights": [
                "Right to request account deletion",
                "Right to opt-out of marketing communications"
            ]
        }
        
    try:
        # If Gemini API key present, call Google Generative AI
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-3.5-flash-lite')
        prompt1 = f"{SYSTEM_PROMPT}\n\nSECTIONS TO ANALYZE:\n"
        for head in headings:
            prompt1 += f"{head}\n"
        res = model.generate_content(prompt1)
        cleaned_text1 = res.text.strip().replace("```json", "").replace("```", "")
        print(f"DEBUG: Gemini response for headings extraction: {cleaned_text1[:1500]}...")
        selected_headings = json.loads(cleaned_text1)  # Debugging output

        

        prompt = f"{SYSTEM_PROMPT1}\n\nSECTIONS TO ANALYZE:\n"
        for section, content in segmented_data.items():
            if section in selected_headings:
                if content.strip():
                    prompt += f"=== {section.upper()} ===\n{content}\n\n"         
        response = model.generate_content(prompt, request_options={"timeout": 60})
        cleaned_text = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned_text)
        
    except Exception as e:
        return {
            "error": f"AI Extraction Failed: {str(e)}",
            "fallback_status": "Rule-based metrics still valid"
        }
