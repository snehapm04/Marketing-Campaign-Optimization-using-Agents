import os
import json
import requests
import base64
import re
from datetime import datetime
from crewai import Agent, Task, Crew
from crewai.tools import BaseTool
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

STABILITY_API_KEY = os.getenv("STABILITY_API_KEY")

class StableDiffusionTool(BaseTool):
    name: str = "Stable Diffusion Image Generator"
    description: str = "Generates marketing images from text prompts using Stability AI (SDXL)."
    
    def _run(self, prompt: str, image_size: str = "512x512") -> str:
        try:
            return self._generate_with_sd(prompt, image_size)
        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Image generation failed: {str(e)}"
            })

    def _generate_with_sd(self, prompt: str, size: str) -> str:
        """Generate image using Stability AI API"""
        # Validate API key
        if not STABILITY_API_KEY:
            return json.dumps({
                "status": "error",
                "message": "STABILITY_API_KEY not found in environment variables"
            })
        
        url = "https://api.stability.ai/v2beta/stable-image/generate/core"
        headers = {
            "Authorization": f"Bearer {STABILITY_API_KEY}",
            "Accept": "application/json"
        }

        # Parse size (smaller default size: 512x512)
        try:
            width, height = map(int, size.split("x"))
        except:
            width, height = 512, 512

        files = {
            "prompt": (None, prompt),
            "output_format": (None, "png"),
            "width": (None, str(width)),
            "height": (None, str(height))
        }

        try:
            response = requests.post(url, headers=headers, files=files, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                img_b64 = data["image"]
                img_bytes = base64.b64decode(img_b64)

                # Save file
                images_dir = "generated_images"
                if not os.path.exists(images_dir):
                    os.makedirs(images_dir)

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"sd_image_{timestamp}.png"
                filepath = os.path.join(images_dir, filename)

                with open(filepath, "wb") as f:
                    f.write(img_bytes)

                return json.dumps({
                    "status": "success",
                    "image_path": filepath,
                    "filename": filename,
                    "prompt": prompt,
                    "size": size,
                    "generated_at": timestamp,
                    "source": "stability_ai"
                })
            else:
                return json.dumps({
                    "status": "error",
                    "message": f"API request failed with status {response.status_code}: {response.text}",
                    "prompt": prompt
                })
        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Exception during API call: {str(e)}",
                "prompt": prompt
            })

def get_image_generation_agent():
    """Create image generation agent using Stable Diffusion"""
    image_tool = StableDiffusionTool()
    
    return Agent(
        role="AI Image Generation Specialist",
        goal="Create compelling marketing images from detailed text descriptions for campaigns using Stable Diffusion API",
        backstory="Creative AI specialist who transforms detailed prompts into stunning visuals using Stability AI's Stable Diffusion. Focuses on creating marketing-ready images that align with brand messaging and target audience preferences.",
        tools=[image_tool],
        verbose=True,
        llm="gemini/gemini-2.5-flash",
        max_iter=3,
        allow_delegation=False
    )

def extract_image_prompt_from_social_plan(social_plan: str) -> str:
    """Extract image prompt from social media plan"""
    try:
        # Try to parse the social plan as JSON
        if isinstance(social_plan, str):
            # Clean up the social plan string to make it valid JSON
            cleaned_plan = social_plan.strip()
            if cleaned_plan.startswith("```json"):
                cleaned_plan = cleaned_plan[7:]  # Remove ```json
            if cleaned_plan.endswith("```"):
                cleaned_plan = cleaned_plan[:-3]  # Remove ```
            
            # Try to parse as JSON
            plan_data = json.loads(cleaned_plan)
            
            # Extract image prompt from the first post
            if "posts" in plan_data and len(plan_data["posts"]) > 0:
                first_post = plan_data["posts"][0]
                if "image_prompt" in first_post:
                    return first_post["image_prompt"]
        
        # If we can't parse it as JSON, try to extract with regex
        match = re.search(r'"image_prompt":\s*"([^"]+)"', social_plan)
        if match:
            image_prompt = match.group(1)
            # Clean up escaped characters
            image_prompt = image_prompt.replace('\\n', ' ').replace('\\"', '"')
            return image_prompt
        
        # If we still can't find it, return a generic prompt
        return "A professional marketing image related to the business"
    except Exception as e:
        print(f"Error extracting image prompt: {e}")
        return "A professional marketing image"

def generate_marketing_image_from_social_plan(social_plan: str, size: str = "512x512"):
    """Generate marketing image using the image prompt from social media plan"""
    try:
        # Extract image prompt from social media plan
        image_prompt = extract_image_prompt_from_social_plan(social_plan)
        
        # If we don't have a meaningful prompt, don't generate an image
        if not image_prompt or image_prompt == "A professional marketing image related to the business":
            return {
                'status': 'skipped',
                'message': 'No specific image prompt found in social media plan',
                'prompt_used': image_prompt
            }
        
        # Create image generation agent
        image_agent = get_image_generation_agent()
        
        # Task: Generate image from prompt
        image_task = Task(
            description=f"Generate a marketing image with the provided prompt. Image size: {size}. Ensure the image is high quality and suitable for social media marketing.\n\nPrompt: {image_prompt}",
            agent=image_agent,
            expected_output="JSON with image path and generation details"
        )
        
        # Create crew with the agent and task
        crew = Crew(
            agents=[image_agent],
            tasks=[image_task],
            verbose=True,
            memory=False  # Disable memory to avoid conflicts
        )
        
        result = crew.kickoff()
        
        return {
            'status': 'success',
            'result': str(result),
            'prompt_used': image_prompt
        }
    except Exception as e:
        return {
            'status': 'failed',
            'error': str(e),
            'prompt_used': 'A professional marketing image'
        }