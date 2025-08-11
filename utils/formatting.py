import discord
from typing import Optional
import re
from .localization import get_text

def enforce_length_limit(response: str, max_chars: int, language: str = "ENGLISH") -> str:
    """Enforces response length limit with smart truncation"""
    if len(response) <= max_chars:
        return response
    
    # Truncate with margin for truncation message
    truncate_message_en = "\n\n[Response truncated to meet length limit]"
    truncate_message_ru = "\n\n[Ответ обрезан для соблюдения лимита длины]"
    
    truncate_msg = truncate_message_ru if language == "RUSSIAN" else truncate_message_en
    available_space = max_chars - len(truncate_msg)
    
    if available_space <= 100:  # If too little space, just truncate
        return response[:max_chars-20] + "..."
    
    truncated = response[:available_space]
    
    # Find good place to cut (end of sentence)
    sentence_endings = ['. ', '! ', '? ', '.\n', '!\n', '?\n']
    best_cut = -1
    
    for ending in sentence_endings:
        pos = truncated.rfind(ending)
        if pos > available_space * 0.6:  # Don't truncate too much
            best_cut = max(best_cut, pos + len(ending.strip()))
    
    if best_cut > 0:
        truncated = truncated[:best_cut]
    
    return truncated + truncate_msg

def extract_length_limit(question: str) -> tuple:
    """Extracts length limit from user request"""
    question_lower = question.lower()
    
    # Determine language
    english_words = ['write', 'your', 'opinion', 'modern', 'life', 'maximum', 'about', 'create', 'make']
    russian_words = ['напиши', 'твое', 'мнение', 'современный', 'жизнь', 'максимум', 'создай', 'сделай']
    
    english_count = sum(1 for word in english_words if word in question_lower)
    russian_count = sum(1 for word in russian_words if word in question_lower)
    language = "ENGLISH" if english_count > russian_count else "RUSSIAN"
    
    # Search for limitations
    # Pattern to search for number + unit of measurement
    number_pattern = r'(\d+)\s*(words?|слов[а-я]*|symbols?|символов|characters?|символ[а-я]*|знаков)'
    match = re.search(number_pattern, question_lower)
    
    # Search for Russian pattern "number symbols count"
    simple_number_pattern = r'(?:число|количество)\s*символов\s*(\d+)'
    simple_match = re.search(simple_number_pattern, question_lower)
    
    # Or number before word symbols in Russian
    reverse_pattern = r'(\d+)\s*(?:символов|символ|characters?|знаков)'
    reverse_match = re.search(reverse_pattern, question_lower)
    
    if match and any(word in question_lower for word in ["maximum", "max", "не более", "максимум", "максимальна", "максимальное"]):
        number = int(match.group(1))
        unit = match.group(2)
        
        # If symbols/characters, return as is
        if any(symbol_word in unit for symbol_word in ['symbol', 'символ', 'character', 'знак']):
            return number, language
    elif simple_match and any(word in question_lower for word in ["maximum", "max", "не более", "максимум", "максимальна", "максимальное"]):
        number = int(simple_match.group(1))
        return number, language
    elif reverse_match and any(word in question_lower for word in ["maximum", "max", "не более", "максимум", "максимальна", "максимальное"]):
        number = int(reverse_match.group(1))
        return number, language
    
    return None, language

def format_ai_response(response: str, max_length: int = 1900) -> str:
    """Format AI response for Discord with proper length limits"""
    # Reserve space for formatting
    prefix = "🤖 **Smart Bot:**\n\n"
    suffix_space = 50  # Space for potential truncation message
    
    available_space = max_length - len(prefix) - suffix_space
    
    if len(response) <= available_space:
        return f"{prefix}{response}"
    
    # If response is too long, truncate it intelligently
    # Try to cut at sentence end
    truncated = response[:available_space]
    
    # Find last sentence ending
    for punct in ['. ', '! ', '? ']:
        last_punct = truncated.rfind(punct)
        if last_punct > available_space * 0.7:  # Don't cut too much
            truncated = truncated[:last_punct + 1]
            break
    
    return f"{prefix}{truncated}\n\n*[Ответ сокращен для соответствия лимитам Discord]*"

def split_long_response(response: str, max_chunk_length: int = 1800) -> list:
    """Split long AI response into multiple Discord-compatible chunks"""
    if len(response) <= max_chunk_length:
        return [format_ai_response(response, max_chunk_length + 100)]
    
    chunks = []
    current_pos = 0
    
    while current_pos < len(response):
        # Calculate chunk size
        chunk_end = min(current_pos + max_chunk_length, len(response))
        chunk = response[current_pos:chunk_end]
        
        # Try to break at sentence boundaries
        if chunk_end < len(response):
            for punct in ['. ', '! ', '? ', '.\n', '!\n', '?\n']:
                last_punct = chunk.rfind(punct)
                if last_punct > len(chunk) * 0.7:
                    chunk = chunk[:last_punct + 1]
                    chunk_end = current_pos + len(chunk)
                    break
        
        # Format the chunk
        if current_pos == 0:
            # First chunk gets the Smart Bot header
            formatted_chunk = f"🤖 **Smart Bot:**\n\n{chunk}"
        else:
            # Subsequent chunks get continuation marker
            formatted_chunk = f"📝 **Continuation:**\n\n{chunk}"
        
        chunks.append(formatted_chunk)
        current_pos = chunk_end
        
        # Safety check to prevent infinite loops
        if len(chunks) > 10:  # Max 10 chunks
            chunks[-1] += "\n\n*[Response too long, showing only part]*"
            break
    
    return chunks

def format_help_command(language: str = 'ru') -> discord.Embed:
    """Create help command embed with language support"""
    embed = discord.Embed(
        title=get_text(language, 'help_title'),
        description=get_text(language, 'help_description'),
        color=0x00ff00
    )
    
    embed.add_field(
        name=get_text(language, 'basic_commands'),
        value=get_text(language, 'basic_commands_text'),
        inline=False
    )
    
    embed.add_field(
        name=get_text(language, 'it_analytics'),
        value=get_text(language, 'it_analytics_text'),
        inline=False
    )
    
    embed.add_field(
        name=get_text(language, 'creative'),
        value=get_text(language, 'creative_text'),
        inline=False
    )
    
    embed.add_field(
        name=get_text(language, 'technical'),
        value=get_text(language, 'technical_text'),
        inline=False
    )
    
    embed.add_field(
        name=get_text(language, 'multilang'),
        value=get_text(language, 'multilang_text'),
        inline=False
    )
    
    embed.add_field(
        name=get_text(language, 'settings'),
        value=get_text(language, 'settings_text'),
        inline=False
    )
    
    embed.set_footer(text=get_text(language, 'footer'))
    return embed
