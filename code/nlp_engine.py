import json
from google import genai

model_name = "gemini-flash-lite-latest"

def summarize_text(full_text, style, api_key):
    try:
        client = genai.Client(api_key=api_key, http_options={'api_version': 'v1beta'})
        prompt = f"Please summarize this document. Style: {style}\n\nDocument:\n{full_text[:20000]}"
        print("calling gemini for summary generation...")
        res = client.models.generate_content(model=model_name, contents=prompt)
        print("summary generated successfully")
        return res.text
    except Exception as e:
        print("error while creating summary:", e)
        return "Could not generate summary because of error: " + str(e)

def get_sentiment_and_intent(text, api_key):
    try:
        client = genai.Client(api_key=api_key, http_options={'api_version': 'v1beta'})
        prompt = f"""
Analyze this text for Sentiment and Intent:
"{text[:3000]}"

Give reply strictly in json format:
{{
    "sentiment": "Positive" or "Neutral" or "Negative",
    "score": 0.8,
    "reason": "short reason",
    "intent": "Inquiry" or "Bug Report" or "Upgrade Request" or "Complaint" or "Praise",
    "key_phrase": "main topic"
}}
"""
        print("calling gemini for sentiment and intent...")
        res = client.models.generate_content(model=model_name, contents=prompt)
        cleaned = res.text.strip().replace("```json", "").replace("```", "")
        data = json.loads(cleaned)
        print("sentiment analysis finished")
        return data
    except Exception as e:
        print("error while parsing sentiment:", e)
        return {
            "sentiment": "Unknown",
            "score": 0.0,
            "reason": str(e),
            "intent": "Unknown",
            "key_phrase": "None"
        }
