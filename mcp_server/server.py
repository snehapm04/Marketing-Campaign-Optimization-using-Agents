# mcp_server/server.py

from fastmcp import FastMCP  # from the FastMCP package / SDK
import asyncio
import json
import os
from typing import Dict, List, Any, Optional

# Import agents
from agents.crewai_agents import run_crewai_pipeline
from agents.autogen_agents import run_autogen_feedback
from agents.image_generation_agent import generate_marketing_image_from_social_plan
from utils.json_formatter import format_final_json

# Instantiate the MCP server
mcp = FastMCP("MarketingMCP")

# Global variables for storing state - properly initialize as attributes
# Use setattr to properly set attributes on the FastMCP instance
if not hasattr(mcp, "chunks_store"):
    setattr(mcp, "chunks_store", {})
if not hasattr(mcp, "pdf_context_store"):
    setattr(mcp, "pdf_context_store", {})

@mcp.tool()
def embed_chunks(file_name: str, chunks: list) -> dict:
    """
    Store the chunks in a server-side dict or storage.
    """
    chunks_store = getattr(mcp, "chunks_store", {})
    chunks_store[file_name] = chunks
    setattr(mcp, "chunks_store", chunks_store)
    return {"status": "stored", "count": len(chunks)}

@mcp.tool()
def query_chunks(file_name: str) -> dict:
    """
    Return stored chunks for the given file name.
    """
    chunks_store = getattr(mcp, "chunks_store", {})
    return {"chunks": chunks_store.get(file_name, [])}

@mcp.tool()
def store_pdf_context(file_name: str, context: str) -> dict:
    """
    Store PDF context for later use in marketing plan generation.
    """
    pdf_context_store = getattr(mcp, "pdf_context_store", {})
    pdf_context_store[file_name] = context
    setattr(mcp, "pdf_context_store", pdf_context_store)
    return {"status": "stored", "file_name": file_name}

@mcp.tool()
def get_pdf_context(file_name: str) -> dict:
    """
    Retrieve stored PDF context.
    """
    pdf_context_store = getattr(mcp, "pdf_context_store", {})
    context = pdf_context_store.get(file_name, "")
    return {"context": context, "file_name": file_name}

@mcp.tool()
def generate_marketing_plan(user_inputs: Dict[str, Any], pdf_file_name: Optional[str] = None) -> dict:
    """
    Generate a complete marketing plan using the multi-agent system.
    This implements the A2A (Agent-to-Agent) protocol by orchestrating multiple agents.
    """
    try:
        # Prepare arguments for the pipeline
        pdf_context = None
        if pdf_file_name:
            pdf_context_store = getattr(mcp, "pdf_context_store", {})
            pdf_context = pdf_context_store.get(pdf_file_name, None)
        
        crew_args = {
            "user_inputs": user_inputs
        }
        
        if pdf_context:
            crew_args["pdf_context"] = pdf_context
        
        # Run the CrewAI pipeline
        crew_result = run_crewai_pipeline(**crew_args)
        
        # Run the AutoGen feedback loop
        content_feedback, platforms, social_plan = run_autogen_feedback(crew_result)
        
        # Format the final JSON
        final_json = format_final_json(user_inputs, social_plan)
        
        return {
            "status": "success",
            "marketing_plan": final_json,
            "feedback": content_feedback,
            "platforms": platforms
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@mcp.tool()
def generate_marketing_image(social_plan: Dict[str, Any]) -> dict:
    """
    Generate marketing image using the social media plan.
    This is part of the A2A protocol where one agent requests image generation from another.
    """
    try:
        # Convert social_plan to string if it's a dict
        if isinstance(social_plan, dict):
            social_plan_str = json.dumps(social_plan)
        else:
            social_plan_str = str(social_plan)
            
        # Generate marketing image
        image_result = generate_marketing_image_from_social_plan(social_plan_str)
        
        return {
            "status": image_result['status'],
            "result": image_result.get('result', ''),
            "prompt_used": image_result.get('prompt_used', ''),
            "message": image_result.get('message', '')
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@mcp.tool()
def get_agent_status() -> dict:
    """
    Get the status of all agents in the system.
    This is part of the A2A protocol for monitoring agent health.
    """
    return {
        "status": "active",
        "agents": [
            {"name": "ProfileAgent", "type": "CrewAI", "status": "ready"},
            {"name": "PromotionAgent", "type": "CrewAI", "status": "ready"},
            {"name": "SegmentationAgent", "type": "CrewAI", "status": "ready"},
            {"name": "ContentGeneratorAgent", "type": "AutoGen", "status": "ready"},
            {"name": "ContentReviewerAgent", "type": "AutoGen", "status": "ready"},
            {"name": "PlatformSelectionAgent", "type": "AutoGen", "status": "ready"},
            {"name": "SocialMediaAgent", "type": "AutoGen", "status": "ready"},
            {"name": "ImageGenerationAgent", "type": "CrewAI", "status": "ready"}
        ]
    }

if __name__ == "__main__":
    print("Starting Marketing MCP Server...")
    print("Press Ctrl+C to stop the server")
    
    # Run the server (FastMCP typically runs over stdio)
    mcp.run()