# agents/reviewer_agent.py
from autogen import AssistantAgent

def create_reviewer_agent(config_list):
    return AssistantAgent(
        name="ContentReviewerAgent",
        llm_config={"config_list": config_list},
        system_message="Refine and evaluate content tone and consistency. Respond in plain text. End your response with 'TERMINATE' when you're done."
    )