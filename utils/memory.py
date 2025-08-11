import json
import os
import asyncio
import aiofiles
from typing import Dict, List, Optional
from datetime import datetime
from config import Config

class MemoryManager:
    """Manages conversation memory for Discord Bot"""
    
    def __init__(self, memory_file: str = None):
        self.memory_file = memory_file or Config.MEMORY_FILE
        self.memory: Dict[str, List[Dict]] = {}
        
    async def load_memory(self) -> bool:
        """Load memory from JSON file"""
        try:
            if os.path.exists(self.memory_file):
                async with aiofiles.open(self.memory_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    if content.strip():
                        self.memory = json.loads(content)
                    else:
                        self.memory = {}
            else:
                self.memory = {}
                await self.save_memory()
            return True
        except Exception as e:
            print(f"Error loading memory: {e}")
            self.memory = {}
            return False
    
    async def save_memory(self) -> bool:
        """Save memory to JSON file"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
            
            async with aiofiles.open(self.memory_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(self.memory, indent=2, ensure_ascii=False))
            return True
        except Exception as e:
            print(f"Error saving memory: {e}")
            return False
    
    async def add_message(self, user_id: str, message: str, response: str = None):
        """Add message to user's memory"""
        user_id = str(user_id)
        
        if user_id not in self.memory:
            self.memory[user_id] = []
        
        # Create message entry
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "response": response
        }
        
        self.memory[user_id].append(entry)
        
        # Keep only last N messages
        if len(self.memory[user_id]) > Config.MAX_MEMORY_MESSAGES:
            self.memory[user_id] = self.memory[user_id][-Config.MAX_MEMORY_MESSAGES:]
        
        await self.save_memory()
    
    def get_user_history(self, user_id: str, limit: int = None) -> List[Dict]:
        """Get user's conversation history"""
        user_id = str(user_id)
        history = self.memory.get(user_id, [])
        
        if limit:
            return history[-limit:]
        return history
    
    def get_context_for_ai(self, user_id: str, limit: int = 5) -> str:
        """Get formatted context for AI"""
        history = self.get_user_history(user_id, limit)
        
        if not history:
            return ""
        
        context_parts = []
        for entry in history[-limit:]:
            if entry.get('message'):
                context_parts.append(f"User: {entry['message']}")
            if entry.get('response'):
                context_parts.append(f"Bot: {entry['response']}")
        
        return "\n".join(context_parts)
    
    async def clear_user_memory(self, user_id: str) -> bool:
        """Clear memory for specific user"""
        user_id = str(user_id)
        
        if user_id in self.memory:
            del self.memory[user_id]
            await self.save_memory()
            return True
        return False
    
    async def get_memory_stats(self) -> Dict:
        """Get memory statistics"""
        total_users = len(self.memory)
        total_messages = sum(len(history) for history in self.memory.values())
        
        return {
            "total_users": total_users,
            "total_messages": total_messages,
            "memory_file": self.memory_file
        }
