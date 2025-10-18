# agents/promotion_agent.py
import os
from dotenv import load_dotenv
from crewai import Agent, Task

load_dotenv()
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

def create_promotion_agent():
    return Agent(
        role="PromotionAgent",
        goal="Selects promotions based on seasonality and region.",
        backstory="Selects promotions based on seasonality and region",
        llm="gemini/gemini-2.5-flash",
        verbose=True
    )

def create_promotion_task(agent, user_context):
    # Handle empty context
    if not user_context or not user_context.strip():
        description = "Select suitable promotions based on seasonality and region. No PDF context available."
    else:
        description = f"Select suitable promotions based on seasonality and region.\n\n{user_context}"
    
    return Task(
        description=description,
        agent=agent,
        expected_output="List of top promotions with expected impact and timing."
    )