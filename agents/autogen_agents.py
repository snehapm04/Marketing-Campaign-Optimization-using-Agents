from autogen import UserProxyAgent
from dotenv import load_dotenv
import os
from agents.content_generator_agent import create_content_generator_agent
from agents.reviewer_agent import create_reviewer_agent
from agents.platform_agent import create_platform_agent
from agents.social_media_agent import create_social_media_agent

load_dotenv()
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

def run_autogen_feedback(crew_result):
    config_list = [
        {
            "model": "gemini-2.5-flash",
            "api_key": GOOGLE_API_KEY,
            "api_type": "google"
        }
    ]

    user_proxy = UserProxyAgent(
        name="UserProxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=3,
        is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE") or "terminate" in x.get("content", "").lower(),
        code_execution_config={"work_dir": "coding", "use_docker": False},
        system_message="A human user proxy agent that terminates conversations when appropriate."
    )

    content_generator = create_content_generator_agent(config_list)
    reviewer_agent = create_reviewer_agent(config_list)
    platform_agent = create_platform_agent(config_list)
    social_agent = create_social_media_agent(config_list)

    # Feedback loop using proper AutoGen conversation patterns
    try:
        # Generate initial content
        user_proxy.initiate_chat(
            content_generator,
            message=f"Generate campaign content using this information:\n{crew_result}\n\nPlease end your response with 'TERMINATE'"
        )
        draft = content_generator.last_message()["content"]
       
        # Review and refine content
        user_proxy.initiate_chat(
            reviewer_agent,
            message=f"Review and refine this content:\n{draft}\n\nPlease end your response with 'TERMINATE'"
        )
        feedback = reviewer_agent.last_message()["content"]
       
        # Get platform recommendations
        user_proxy.initiate_chat(
            platform_agent,
            message="List best 3+ platforms for this campaign.\n\nPlease end your response with 'TERMINATE'"
        )
        platforms = platform_agent.last_message()["content"]
       
        # Generate social media schedule with proper JSON format
        user_proxy.initiate_chat(
            social_agent,
            message=f"Generate a detailed social media content plan in JSON format using this information:\nRetailer Information: {crew_result}\nPlatform Recommendations: {platforms}\n\nRespond ONLY with valid JSON. End your response with 'TERMINATE'"
        )
        social_plan = social_agent.last_message()["content"]

        return feedback, platforms, social_plan
    except Exception as e:
        # Return default values if AutoGen fails
        return "Content review not available", "Platform recommendations not available", "Social media schedule not available"