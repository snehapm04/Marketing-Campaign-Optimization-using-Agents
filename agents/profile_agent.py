# agents/profile_agent.py
import os
from dotenv import load_dotenv
from crewai import Agent, Task

load_dotenv()
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

def create_profile_agent():
    return Agent(
        role="ProfileAgent",
        goal="Builds retailer profiles using RAG context.",
        backstory="Builds retailer profiles using RAG context",
        llm="gemini/gemini-2.5-flash",
        verbose=True
    )

def create_profile_task(agent, user_context):
    # Handle empty context
    if not user_context or not user_context.strip():
        description = "Analyze retailer info from user input. No PDF context available."
    else:
        description = f"Analyze retailer info from user input or PDF.\n\n{user_context}"
    
    return Task(
        description=description,
        agent=agent,
        expected_output="Structured summary of retailer profile including region, season, and customer insights."
    )