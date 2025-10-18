# agents/json_export_agent.py
import os
import json
from datetime import datetime
from autogen import AssistantAgent

def create_json_export_agent(config_list):
    return AssistantAgent(
        name="JSONExportAgent",
        llm_config={"config_list": config_list},
        system_message="""Create platform-specific JSON files for direct API posting to social media platforms like Facebook, Instagram, Twitter, LinkedIn, WhatsApp, and Email. 
        Generate separate JSON files for each platform with the appropriate format and structure for that platform's API.
        For each platform, include all necessary fields for posting including text content, media references, and metadata.
        Respond in plain text. End your response with 'TERMINATE' when you're done."""
    )

def generate_platform_specific_json(social_media_plan):
    """Generate platform-specific JSON formats for direct API posting"""
    try:
        posts = social_media_plan.get("posts", [])
        if not posts:
            return {}
        
        post = posts[0]  # Use only the first post as per requirements
        retailer_name = social_media_plan.get("retailer_name", "Unknown Retailer")
        platforms = post.get("platforms", [])
        
        platform_jsons = {}
        
        # Facebook JSON format
        if "facebook" in [p.lower() for p in platforms]:
            platform_jsons["facebook"] = {
                "message": f"{post.get('slogan', '')}\n\n{post.get('content', '')}\n\n{post.get('ad_text', '')}",
                "link": "",
                "caption": post.get('slogan', ''),
                "description": post.get('content', ''),
                "published": True,
                "scheduled_publish_time": "",
                "multi_share_end_card": True,
                "retailer": retailer_name
            }
        
        # Instagram JSON format
        if "instagram" in [p.lower() for p in platforms]:
            platform_jsons["instagram"] = {
                "caption": f"{post.get('slogan', '')}\n\n{post.get('content', '')}\n\n{post.get('ad_text', '')}",
                "media_type": "IMAGE",
                "image_prompt": post.get('image_prompt', ''),
                "retailer": retailer_name
            }
        
        # Twitter/X JSON format
        if "twitter" in [p.lower() for p in platforms] or "x" in [p.lower() for p in platforms]:
            platform_jsons["twitter"] = {
                "text": f"{post.get('slogan', '')} {post.get('content', '')}",
                "retailer": retailer_name
            }
        
        # LinkedIn JSON format
        if "linkedin" in [p.lower() for p in platforms]:
            platform_jsons["linkedin"] = {
                "author": f"urn:li:organization:{retailer_name}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": f"{post.get('slogan', '')}\n\n{post.get('content', '')}\n\n{post.get('ad_text', '')}"
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                },
                "retailer": retailer_name
            }
        
        # WhatsApp JSON format (for business API)
        if "whatsapp" in [p.lower() for p in platforms]:
            platform_jsons["whatsapp"] = {
                "messaging_product": "whatsapp",
                "to": "",
                "text": {
                    "body": f"*{post.get('slogan', '')}*\n\n{post.get('content', '')}\n\n{post.get('ad_text', '')}"
                },
                "retailer": retailer_name
            }
        
        # Email JSON format
        if "email" in [p.lower() for p in platforms]:
            platform_jsons["email"] = {
                "subject": post.get('slogan', ''),
                "body": f"<h1>{post.get('slogan', '')}</h1>\n<p>{post.get('content', '')}</p>\n<p>{post.get('ad_text', '')}</p>",
                "from": "",
                "to": [],
                "retailer": retailer_name
            }
        
        return platform_jsons
    
    except Exception as e:
        print(f"Error generating platform-specific JSON: {e}")
        return {}

def save_social_media_json(social_media_plan, retailer_name="Unknown_Retailer"):
    """Save social media plan as JSON file for direct platform posting"""
    try:
        # Create directory for social media posts
        social_media_dir = "social_media_posts"
        if not os.path.exists(social_media_dir):
            os.makedirs(social_media_dir)
        
        # Generate platform-specific JSONs
        platform_jsons = generate_platform_specific_json(social_media_plan)
        
        # Create timestamped filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save each platform-specific JSON
        saved_files = []
        for platform, json_data in platform_jsons.items():
            filename = f"{retailer_name}_{platform}_{timestamp}.json"
            filepath = os.path.join(social_media_dir, filename)
            
            # Save the platform-specific JSON
            with open(filepath, 'w') as f:
                json.dump(json_data, f, indent=4)
            
            saved_files.append(filepath)
        
        # Also save the original social media plan
        original_filename = f"{retailer_name}_original_{timestamp}.json"
        original_filepath = os.path.join(social_media_dir, original_filename)
        with open(original_filepath, 'w') as f:
            json.dump(social_media_plan, f, indent=4)
        saved_files.append(original_filepath)
        
        return {
            'status': 'success',
            'filepaths': saved_files,
            'count': len(saved_files)
        }
    except Exception as e:
        return {
            'status': 'failed',
            'error': str(e)
        }