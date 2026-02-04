import os
from dotenv import load_dotenv

"""
Configuration Management.
Loads environment variables from a .env file and provides them as a Config class.
"""

# Load environment variables from .env file in the project root
load_dotenv()

class Config:
    """
    Application configuration settings.
    """
    # Your Discord Application Client ID (from Discord Developer Portal)
    DISCORD_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID")
    
    # Not strictly used for RPC but kept for potential future features
    DISCORD_CLIENT_SECRET = os.getenv("DISCORD_CLIENT_SECRET")
    
    # Secret key for Flask sessions/security
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
