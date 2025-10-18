# agents/segmentation_agent.py
import os
from dotenv import load_dotenv
from crewai import Agent, Task

load_dotenv()
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

def create_segmentation_agent():
    return Agent(
        role="SegmentationAgent",
        goal="Clusters customer groups for targeting.",
        backstory="Clusters customer groups for targeting",
        llm="gemini/gemini-2.5-flash",
        verbose=True
    )

def create_segmentation_task(agent, user_context):
    # Handle empty context
    if not user_context or not user_context.strip():
        description = "Cluster customer groups for targeting. No PDF context available."
    else:
        description = f"Cluster customer groups for targeting.\n\n{user_context}"
    
    return Task(
        description=description,
        agent=agent,
        expected_output="Segmented customer groups with demographics and preferences."
    )