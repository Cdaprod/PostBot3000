# socials.py

import os
import logging
from typing import List

from dotenv import load_dotenv
import tweepy
from linkedin_api import Linkedin
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

# X.com (Twitter) Configuration
X_API_KEY = os.getenv("X_API_KEY")
X_API_SECRET = os.getenv("X_API_SECRET")
X_ACCESS_TOKEN = os.getenv("X_ACCESS_TOKEN")
X_ACCESS_TOKEN_SECRET = os.getenv("X_ACCESS_TOKEN_SECRET")

# LinkedIn Configuration
LINKEDIN_USERNAME = os.getenv("LINKEDIN_USERNAME")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")

# Facebook Configuration
FACEBOOK_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")
FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
FACEBOOK_GRAPH_API_URL = "https://graph.facebook.com/v16.0"

# Initialize X.com (Twitter) API
def init_x_api():
    try:
        auth = tweepy.OAuth1UserHandler(
            X_API_KEY,
            X_API_SECRET,
            X_ACCESS_TOKEN,
            X_ACCESS_TOKEN_SECRET
        )
        x_api = tweepy.API(auth)
        # Verify credentials
        x_api.verify_credentials()
        logger.info("X.com (Twitter) authentication successful.")
        return x_api
    except Exception as e:
        logger.error(f"X.com (Twitter) authentication failed: {e}")
        return None

x_api = init_x_api()

# Initialize LinkedIn API
def init_linkedin_api():
    try:
        linkedin = Linkedin(LINKEDIN_USERNAME, LINKEDIN_PASSWORD)
        # Simple request to verify credentials
        profile = linkedin.get_profile()
        first_name = profile.get('firstName', {}).get('localized', {}).get('en_US', '')
        logger.info(f"LinkedIn authentication successful for user: {first_name}")
        return linkedin
    except Exception as e:
        logger.error(f"LinkedIn authentication failed: {e}")
        return None

linkedin_api = init_linkedin_api()

# Function to post to X.com (Twitter)
def post_to_x(text: str) -> dict:
    """
    Post a tweet to X.com (Twitter).

    Args:
        text (str): The content of the tweet.

    Returns:
        dict: Status of the operation.
    """
    if not x_api:
        return {"status": "error", "message": "X.com (Twitter) API not initialized."}
    
    try:
        if len(text) > 280:
            logger.warning("Tweet exceeds 280 characters and will be truncated.")
            text = text[:277] + "..."
        x_api.update_status(status=text)
        logger.info("Tweet posted successfully.")
        return {"status": "success", "message": "Tweet posted successfully."}
    except Exception as e:
        logger.error(f"Failed to post tweet: {e}")
        return {"status": "error", "message": str(e)}

# Function to post to LinkedIn
def post_to_linkedin(text: str) -> dict:
    """
    Post an update to LinkedIn.

    Args:
        text (str): The content of the LinkedIn post.

    Returns:
        dict: Status of the operation.
    """
    if not linkedin_api:
        return {"status": "error", "message": "LinkedIn API not initialized."}
    
    try:
        linkedin_api.submit_share(comment=text)
        logger.info("LinkedIn post submitted successfully.")
        return {"status": "success", "message": "LinkedIn post submitted successfully."}
    except Exception as e:
        logger.error(f"Failed to post to LinkedIn: {e}")
        return {"status": "error", "message": str(e)}

# Function to post to Facebook
def post_to_facebook(text: str) -> dict:
    """
    Post an update to Facebook Page.

    Args:
        text (str): The content of the Facebook post.

    Returns:
        dict: Status of the operation.
    """
    if not FACEBOOK_PAGE_ACCESS_TOKEN or not FACEBOOK_PAGE_ID:
        return {"status": "error", "message": "Facebook credentials not properly configured."}
    
    try:
        url = f"{FACEBOOK_GRAPH_API_URL}/{FACEBOOK_PAGE_ID}/feed"
        payload = {
            "message": text,
            "access_token": FACEBOOK_PAGE_ACCESS_TOKEN
        }
        response = requests.post(url, data=payload)
        result = response.json()
        if response.status_code == 200:
            logger.info("Facebook post submitted successfully.")
            return {"status": "success", "message": "Facebook post submitted successfully.", "post_id": result.get("id")}
        else:
            error_message = result.get("error", {}).get("message", "Unknown error.")
            logger.error(f"Failed to post to Facebook: {error_message}")
            return {"status": "error", "message": error_message}
    except Exception as e:
        logger.error(f"Failed to post to Facebook: {e}")
        return {"status": "error", "message": str(e)}

# Unified function to post to multiple platforms
def post_to_socials(text: str, platforms: List[str]) -> dict:
    """
    Post content to specified social media platforms.

    Args:
        text (str): The content to post.
        platforms (List[str]): List of platforms to post to (e.g., ["x", "linkedin", "facebook"]).

    Returns:
        dict: Status of each post operation.
    """
    responses = {}
    for platform in platforms:
        platform_lower = platform.lower()
        if platform_lower in ["x", "twitter", "twitter.com", "x.com"]:
            responses["x"] = post_to_x(text)
        elif platform_lower == "linkedin":
            responses["linkedin"] = post_to_linkedin(text)
        elif platform_lower in ["facebook", "fb"]:
            responses["facebook"] = post_to_facebook(text)
        else:
            responses[platform] = {"status": "error", "message": "Unsupported platform."}
    return responses