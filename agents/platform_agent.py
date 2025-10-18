# agents/platform_agent.py
from autogen import AssistantAgent

def create_platform_agent(config_list):
    return AssistantAgent(
        name="PlatformSelectionAgent",
        llm_config={"config_list": config_list},
        system_message="Recommend optimal channels (Facebook, Instagram, LinkedIn, Email, Twitter). Respond in plain text. End your response with 'TERMINATE' when you're done."
    )