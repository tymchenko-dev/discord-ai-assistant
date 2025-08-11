"""
Additional utilities for Discord Bot
"""

import asyncio
import logging
from typing import List, Dict, Any
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class CommandCooldown:
    """Simple command cooldown system"""
    
    def __init__(self):
        self.cooldowns: Dict[str, float] = {}
    
    def is_on_cooldown(self, user_id: str, command: str, cooldown_seconds: int = 3) -> bool:
        """Check if user is on cooldown for command"""
        key = f"{user_id}:{command}"
        now = datetime.now().timestamp()
        
        if key in self.cooldowns:
            if now - self.cooldowns[key] < cooldown_seconds:
                return True
        
        self.cooldowns[key] = now
        return False

class MessageFilter:
    """Filter inappropriate content"""
    
    BLOCKED_WORDS = [
        # Add words you want to filter
        
    ]
    
    @classmethod
    def is_appropriate(cls, message: str) -> bool:
        """Check if message is appropriate"""
        message_lower = message.lower()
        
        for word in cls.BLOCKED_WORDS:
            if word in message_lower:
                return False
        
        return True

class ContextBuilder:
    """Build conversation context for AI"""
    
    @staticmethod
    def build_system_prompt(user_name: str = None) -> str:
        """Build system prompt for AI"""
        base_prompt = """Ты полезный AI-помощник в Discord сервере. 
Отвечай дружелюбно и конструктивно. 
Если не знаешь ответ, так и скажи.
Используй эмодзи для выразительности, но не переборщи."""
        
        if user_name:
            base_prompt += f"\nТы общаешься с пользователем {user_name}."
        
        return base_prompt
    
    @staticmethod
    def format_conversation_context(history: List[Dict], limit: int = 5) -> str:
        """Format conversation history for AI context"""
        if not history:
            return ""
        
        context_parts = ["Предыдущие сообщения:"]
        
        for entry in history[-limit:]:
            timestamp = entry.get('timestamp', '')[:16]  # YYYY-MM-DDTHH:MM
            message = entry.get('message', '')
            response = entry.get('response', '')
            
            context_parts.append(f"[{timestamp}]")
            context_parts.append(f"Пользователь: {message}")
            if response:
                context_parts.append(f"Ассистент: {response}")
            context_parts.append("")
        
        return "\n".join(context_parts)

class ResponseValidator:
    """Validate AI responses before sending"""
    
    @staticmethod
    def validate_response(response: str) -> tuple[bool, str]:
        """Validate AI response"""
        if not response or not response.strip():
            return False, "Пустой ответ от AI"
        
        if len(response) > 4000:  # Discord limit with some buffer
            return False, "Ответ слишком длинный"
        
        # Check for potentially harmful content
        harmful_indicators = ['http://', 'https://', '@everyone', '@here']
        response_lower = response.lower()
        
        for indicator in harmful_indicators:
            if indicator in response_lower:
                return False, f"Ответ содержит потенциально вредный контент: {indicator}"
        
        return True, "OK"

async def test_ollama_connection(base_url: str = "http://localhost:11434") -> Dict[str, Any]:
    """Test Ollama connection and return status info"""
    try:
        import aiohttp
        
        async with aiohttp.ClientSession() as session:
            # Test basic connection
            async with session.get(f"{base_url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as response:
                if response.status == 200:
                    data = await response.json()
                    models = [model['name'] for model in data.get('models', [])]
                    
                    return {
                        "status": "connected",
                        "models": models,
                        "model_count": len(models),
                        "url": base_url
                    }
                else:
                    return {
                        "status": "error",
                        "error": f"HTTP {response.status}",
                        "url": base_url
                    }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "url": base_url
        }

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup logging for the application"""
    # Create logs directory if it doesn't exist
    import os
    os.makedirs("logs", exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
        handlers=[
            logging.FileHandler('logs/bot.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

# Example usage functions
async def example_ai_conversation():
    """Example of how to use the AI client"""
    from ollama_client import OllamaClient
    
    async with OllamaClient() as client:
        # Test connection
        health = await client.check_health()
        print(f"Ollama health: {health}")
        
        if health:
            # Generate response
            response = await client.generate("Привет! Как дела?")
            print(f"AI response: {response}")

def example_memory_usage():
    """Example of how to use memory manager"""
    from utils.memory import MemoryManager
    
    async def memory_example():
        memory = MemoryManager()
        await memory.load_memory()
        
        # Add conversation
        await memory.add_message("123456", "Привет!", "Привет! Как дела?")
        
        # Get history
        history = memory.get_user_history("123456")
        print(f"User history: {history}")
        
        # Get context for AI
        context = memory.get_context_for_ai("123456")
        print(f"AI context: {context}")
    
    asyncio.run(memory_example())

if __name__ == "__main__":
    # Run examples
    print("🧪 Тестирование утилит...")
    
    # Test Ollama connection
    async def main():
        result = await test_ollama_connection()
        print(f"Ollama status: {result}")
    
    asyncio.run(main())
