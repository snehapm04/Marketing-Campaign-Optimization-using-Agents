# utils/json_formatter.py
import json
import re


def format_final_json(user_inputs,social_plan):
    # Try to extract JSON from social_plan if it contains JSON
    social_media_content = extract_json_from_response(social_plan)
   
    final_json = {
        "RetailerProfile": user_inputs if user_inputs else {"Source": "PDF/Chunks"},
        "SocialMediaPlan": social_media_content
    }
    return final_json


def extract_json_from_response(response):
    """Extract JSON content from a response string"""
    if not response:
        return {"posts": []}
   
    json_match = re.search(r'\{.*\}', response, re.DOTALL)
    if json_match:
        try:
            json_str = json_match.group(0)
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
   
    return {
        "raw_response": response,
        "posts": []
    }



