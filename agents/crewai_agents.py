# agents/crewai_agents.py
import os
from dotenv import load_dotenv
from crewai import Crew
from agents.profile_agent import create_profile_agent, create_profile_task
from agents.promotion_agent import create_promotion_agent, create_promotion_task
from agents.segmentation_agent import create_segmentation_agent, create_segmentation_task

load_dotenv()
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

def run_crewai_pipeline(user_inputs, pdf_context=None):
    # Using explicit model provider specification to avoid "models/" prefix issue
    profile_agent = create_profile_agent()
    promotion_agent = create_promotion_agent()
    segmentation_agent = create_segmentation_agent()

    # Format user inputs for the agents
    user_context = ""
    if user_inputs:
        user_context = f"Retailer Information:\n"
        for key, value in user_inputs.items():
            if value:  # Only include non-empty values
                user_context += f"- {key}: {value}\n"
   
    if pdf_context:
        user_context += f"\nPDF Context: {pdf_context}"

    task1 = create_profile_task(profile_agent, user_context)
    task2 = create_promotion_task(promotion_agent, user_context)
    task3 = create_segmentation_task(segmentation_agent, user_context)

    crew = Crew(
        agents=[profile_agent, promotion_agent, segmentation_agent],
        tasks=[task1, task2, task3],
        verbose=True
    )

    crew_result = crew.kickoff()
    return crew_result
