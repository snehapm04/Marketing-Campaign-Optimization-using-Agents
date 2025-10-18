# agents/content_generator_agent.py
from autogen import AssistantAgent

def create_content_generator_agent(config_list):
    return AssistantAgent(
        name="ContentGeneratorAgent",
        llm_config={"config_list": config_list},
        system_message="Generate ad slogans, copy, and visuals for campaigns. Respond in plain text. End your response with 'TERMINATE' when you're done."
    )