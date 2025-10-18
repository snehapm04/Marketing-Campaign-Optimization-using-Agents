# agents/social_media_agent.py
from autogen import AssistantAgent

def create_social_media_agent(config_list):
    return AssistantAgent(
        name="SocialMediaAgent",
        llm_config={"config_list": config_list},
        system_message="""Generate a detailed social media content plan in JSON format with the following structure:
{
  "retailer_name": "Name of the retailer",
  "posts": [
    {
      "slogan": "Catchy slogan for the post",
      "ad_text": "Engaging ad copy",
      "content": "Detailed content for the post",
      "image_prompt": "Description for generating an image",
      "platforms": ["Platform1", "Platform2"],
      "frequency": "How often to post (daily/weekly/bi-weekly)"
    }
  ]
}
IMPORTANT: Generate ONLY ONE post in the posts array. The post should be suitable for all listed platforms. Respond ONLY with valid JSON. End your response with 'TERMINATE' when you're done."""
    )