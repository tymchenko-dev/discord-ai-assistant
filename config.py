import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for Discord Bot"""
    
    # Discord settings
    DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
    COMMAND_PREFIX = os.getenv('COMMAND_PREFIX', '!')
    
    # Ollama settings
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mistral')
    
    # Bot settings
    MAX_MESSAGE_LENGTH = int(os.getenv('MAX_MESSAGE_LENGTH', '2000'))
    MAX_MEMORY_MESSAGES = int(os.getenv('MAX_MEMORY_MESSAGES', '10'))
    
    # File paths
    MEMORY_FILE = 'data/memory.json'
    
    # Bot appearance
    BOT_NAME = os.getenv('BOT_NAME', 'Smart Bot')
    BOT_AVATAR = os.getenv('BOT_AVATAR', '🤖')
    
    @classmethod
    def validate(cls):
        """Validate that all required configuration is present"""
        if not cls.DISCORD_TOKEN:
            raise ValueError("DISCORD_TOKEN is required in .env file")
        
        return True
