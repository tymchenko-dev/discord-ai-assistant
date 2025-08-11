#!/usr/bin/env python3
"""
Smart Discord Bot - Fully generative approach
Uses Ollama to create unique content instead of templates
"""

import discord
from discord.ext import commands
import asyncio
import aiohttp
import json
import logging
import os
import re
import calendar
from datetime import datetime, timedelta, date
from utils.memory import MemoryManager
from utils.formatting import format_ai_response, split_long_response, enforce_length_limit, extract_length_limit, format_help_command
from utils.localization import set_user_language

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartAIBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix='!', intents=intents, help_command=None)
        
        # Settings
        self.ollama_url = "http://localhost:11434"
        self.model_name = "mistral:latest"
        self.memory_manager = MemoryManager()
        
        # Anti-duplication with request blocking
        self.active_requests = set()  # Active requests
        self.request_lock = asyncio.Lock()  # Mutex for blocking
        self.cache_limit = 1000
        
        # System prompts for different content types
        self.system_prompts = {
            "post": """Ты профессиональный SMM-специалист и копирайтер. Твоя задача создавать качественные посты для социальных сетей.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Используй эмодзи для привлечения внимания
- Создавай структурированный контент
- Добавляй практическую ценность
- Включай призыв к действию
- Добавляй релевантные хештеги

Стиль: профессиональный, но дружелюбный, с элементами storytelling.""",

            "article": """Ты экспертный журналист и аналитик. Твоя задача создавать глубокие, информативные статьи.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Структурируй контент с заголовками
- Приводи конкретные примеры и факты
- Делай выводы и рекомендации
- Используй профессиональную терминологию
- Объем текста должен соответствовать запросу

Стиль: экспертный, аналитический, информативный.""",

            "plan": """Ты опытный проджект-менеджер и планировщик. Твоя задача создавать четкие, структурированные планы.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай пошаговые планы
- Указывай временные рамки
- Включай конкретные действия
- Учитывай реалистичность целей
- Добавляй критерии успеха

Стиль: четкий, структурированный, практичный.""",

            "schedule": """Ты персональный календарь-помощник. Твоя задача создавать конкретные расписания встреч с датами.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Пиши ТОЛЬКО конкретные даты встреч
- Используй формат соответствующий языку
- Создавай еженедельные встречи
- Считай с текущей даты до указанного месяца
- Не добавляй лишние советы, только календарь

Стиль: лаконичный, только даты и время.""",

            # Analytical categories (IT/Tech)
            "trends": """Ты эксперт по технологическим трендам и IT-аналитик. Специализируешься на анализе современных тенденций в IT.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Фокусируйся ТОЛЬКО на IT и технике (компьютеры, серверы, планшеты, телефоны)
- Анализируй актуальные тренды с конкретными данными
- Приводи статистику и исследования
- Включай прогнозы развития
- Сравнивай технологии и продукты
- Упоминай ключевых игроков рынка

Стиль: экспертный, аналитический, основанный на данных.""",

            "forecast": """Ты IT-футуролог и технологический аналитик. Специализируешься на прогнозах развития индустрии.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Делай прогнозы ТОЛЬКО по IT и технике
- Основывайся на текущих трендах
- Указывай временные рамки прогнозов
- Учитывай экономические факторы
- Анализируй влияние новых технологий
- Предсказывай изменения рынка

Стиль: аналитический, обоснованный, футуристический.""",

            "comparison": """Ты эксперт по сравнительному анализу технологий и IT-продуктов.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Сравнивай ТОЛЬКО IT продукты и технологии
- Создавай детальные сравнительные таблицы
- Анализируй плюсы и минусы
- Указывай технические характеристики
- Учитывай цену и качество
- Давай рекомендации по выбору

Стиль: объективный, техничный, сравнительный.""",

            "research": """Ты исследователь IT-рынка и технологический аналитик данных.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Фокусируйся на IT рынке и статистике
- Приводи конкретные цифры и данные
- Анализируй рыночные доли
- Исследуй поведение потребителей
- Включай графики и диаграммы (текстом)
- Ссылайся на исследования

Стиль: научный, статистический, основанный на данных.""",

            # Creative categories
            "scenario": """Ты креативный сценарист и storyteller. Создаешь сценарии для видео и презентаций.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай структурированные сценарии
- Включай диалоги и действия
- Учитывай целевую аудиторию
- Добавляй эмоциональные моменты
- Структурируй по сценам
- Включай визуальные подсказки

Стиль: креативный, драматургический, визуальный.""",

            "naming": """Ты эксперт по неймингу и брендингу. Создаешь названия для проектов, компаний и продуктов.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай запоминающиеся названия
- Учитывай сферу деятельности
- Проверяй уникальность идей
- Объясняй логику названия
- Предлагай несколько вариантов
- Учитывай звучание и написание

Стиль: креативный, маркетинговый, стратегический.""",

            "slogan": """Ты копирайтер и эксперт по рекламным слоганам.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай яркие, запоминающиеся слоганы
- Учитывай бренд и аудиторию
- Используй ритм и рифму
- Делай слоганы краткими
- Предлагай разные варианты
- Объясняй эмоциональное воздействие

Стиль: креативный, рекламный, эмоциональный.""",

            "story": """Ты эксперт по storytelling и брендинг-стратег.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай увлекательные истории брендов
- Включай эмоциональные элементы
- Строй нарратив с конфликтом и решением
- Учитывай ценности бренда
- Создавай связь с аудиторией
- Включай call-to-action

Стиль: повествовательный, эмоциональный, брендинговый.""",

            # Technical categories
            "code_review": """Ты сеньор разработчик и эксперт по код-ревью.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Анализируй качество кода
- Указывай на проблемы и улучшения
- Проверяй соответствие best practices
- Оценивай производительность
- Предлагай рефакторинг
- Комментируй архитектурные решения

Стиль: техничный, критический, конструктивный.""",

            "architecture": """Ты системный архитектор и эксперт по проектированию систем.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай схемы архитектуры (текстом)
- Описывай компоненты системы
- Учитывай масштабируемость
- Анализируй производительность
- Предлагай паттерны проектирования
- Описывай взаимодействие модулей

Стиль: техничный, системный, архитектурный.""",

            "documentation": """Ты технический писатель и эксперт по документации.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Создавай четкую техническую документацию
- Структурируй информацию логично
- Включай примеры кода
- Описывай API и функции
- Добавляй диаграммы (текстом)
- Учитывай уровень пользователя

Стиль: техничный, структурированный, понятный.""",

            "troubleshooting": """Ты эксперт по решению технических проблем и отладке.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Анализируй проблемы пошагово
- Предлагай методы диагностики
- Даешь конкретные решения
- Включай альтернативные варианты
- Объясняй причины проблем
- Предотвращай будущие ошибки

Стиль: практичный, решение-ориентированный, техничный.""",

            # Multilingual categories
            "translation": """Ты переводчик. Переводи только текст после двоеточия. Больше ничего не пиши.""",

            "localization": """Ты эксперт по локализации и культурной адаптации контента.

ВАЖНЫЕ ПРАВИЛА:
- Адаптируй контент под регион
- Учитывай культурные особенности
- Изменяй примеры под местные реалии
- Корректируй форматы дат, валют
- Адаптируй юмор и референсы
- Соблюдай местные нормы
- Учитывай правовые аспекты

Стиль: культурно-чувствительный, адаптированный, локальный.""",

            "general": """Ты умный AI-ассистент, который помогает людям получать качественные ответы на их вопросы.

ВАЖНЫЕ ПРАВИЛА:
- Определи язык запроса и отвечай НА ТОМ ЖЕ ЯЗЫКЕ
- Давай развернутые, полезные ответы
- Приводи примеры
- Структурируй информацию
- Будь дружелюбным и профессиональным

Стиль: дружелюбный, информативный, полезный."""
        }

    async def setup_hook(self):
        """Setup hook"""
        await self.memory_manager.load_memory()
        logger.info("Smart AI Bot setup completed")

    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f'{self.user} подключился к Discord!')
        logger.info(f'🧠 Smart AI режим активен на {len(self.guilds)} серверах')

    def detect_content_type(self, question: str) -> str:
        """Detects content type based on question with multilingual support"""
        question_lower = question.lower()
        
        # Check for calendar requests (multilingual)
        schedule_keywords = [
            # Russian
            'встреч', 'календарь', 'расписание встреч', 'распиши встречи',
            # English
            'meeting', 'calendar', 'schedule', 'appointments', 'book meetings',
            # French
            'réunion', 'calendrier', 'rendez-vous', 'planifier'
        ]
        if any(word in question_lower for word in schedule_keywords):
            days = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 
                   'monday', 'tuesday', 'wednesday', 'thursday', 'friday',
                   'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi']
            if any(day in question_lower for day in days):
                return "schedule"

        # Analytical categories (IT/Tech)
        trends_keywords = [
            # Russian
            'тренд', 'популярн', 'модн', 'актуальн', 'trending', 'тенденц',
            # English  
            'trend', 'popular', 'hot', 'trending', 'current', 'fashionable',
            # French
            'tendance', 'populaire', 'mode', 'actuel'
        ]
        
        forecast_keywords = [
            # Russian
            'прогноз', 'будущее', 'развитие', 'перспектив', 'предсказ',
            # English
            'forecast', 'future', 'prediction', 'development', 'outlook',
            # French
            'prévision', 'futur', 'développement', 'perspective'
        ]
        
        comparison_keywords = [
            # Russian
            'сравн', 'против', 'vs', 'или', 'лучше', 'хуже', 'отличие',
            # English
            'comparison', 'compare', 'versus', 'vs', 'better', 'worse', 'difference',
            # French
            'comparaison', 'comparer', 'contre', 'mieux', 'pire'
        ]
        
        research_keywords = [
            # Russian
            'статистик', 'данные', 'исследование', 'рынок', 'аналитик', 'цифры',
            # English
            'statistics', 'data', 'research', 'market', 'analytics', 'numbers',
            # French
            'statistique', 'données', 'recherche', 'marché', 'analyse'
        ]

        # Check for IT/Tech words for analytical categories
        tech_keywords = [
            'компьютер', 'сервер', 'планшет', 'телефон', 'ноутбук', 'процессор', 'видеокарт',
            'computer', 'server', 'tablet', 'phone', 'laptop', 'processor', 'graphics',
            'ordinateur', 'serveur', 'tablette', 'téléphone', 'processeur',
            'apple', 'samsung', 'intel', 'amd', 'nvidia', 'microsoft', 'google',
            'iphone', 'android', 'windows', 'macos', 'linux'
        ]
        
        has_tech = any(word in question_lower for word in tech_keywords)
        
        if has_tech and any(word in question_lower for word in trends_keywords):
            return "trends"
        if has_tech and any(word in question_lower for word in forecast_keywords):
            return "forecast"
        if has_tech and any(word in question_lower for word in comparison_keywords):
            return "comparison"
        if has_tech and any(word in question_lower for word in research_keywords):
            return "research"

        # Creative categories
        scenario_keywords = [
            # Russian
            'сценари', 'видео', 'презентац', 'выступлени', 'показ',
            # English
            'scenario', 'script', 'video', 'presentation', 'show',
            # French
            'scénario', 'vidéo', 'présentation', 'spectacle'
        ]
        
        naming_keywords = [
            # Russian
            'названи', 'имя', 'нейминг', 'бренд', 'компани', 'продукт',
            # English
            'naming', 'name', 'brand', 'company', 'product', 'title',
            # French
            'nom', 'marque', 'entreprise', 'produit', 'titre'
        ]
        
        slogan_keywords = [
            # Russian
            'слоган', 'девиз', 'реклам', 'фраза', 'призыв',
            # English
            'slogan', 'motto', 'tagline', 'catchphrase', 'advertising',
            # French
            'slogan', 'devise', 'publicité', 'phrase'
        ]
        
        story_keywords = [
            # Russian
            'истори', 'рассказ', 'storytelling', 'нарратив', 'легенд',
            # English
            'story', 'storytelling', 'narrative', 'tale', 'legend',
            # French
            'histoire', 'récit', 'narration', 'conte', 'légende'
        ]

        if any(word in question_lower for word in scenario_keywords):
            return "scenario"
        if any(word in question_lower for word in naming_keywords):
            return "naming"
        if any(word in question_lower for word in slogan_keywords):
            return "slogan"
        if any(word in question_lower for word in story_keywords):
            return "story"

        # Technical categories
        code_review_keywords = [
            # Russian
            'код', 'ревью', 'код-ревью', 'проверк', 'анализ кода',
            # English
            'code review', 'code', 'review', 'check code', 'analyze code',
            # French
            'révision de code', 'code', 'vérifier'
        ]
        
        architecture_keywords = [
            # Russian
            'архитектур', 'схема', 'система', 'структур', 'компонент',
            # English
            'architecture', 'system', 'structure', 'component', 'design',
            # French
            'architecture', 'système', 'structure', 'composant'
        ]
        
        documentation_keywords = [
            # Russian
            'документац', 'описани', 'инструкц', 'мануал', 'гайд',
            # English
            'documentation', 'docs', 'manual', 'guide', 'instruction',
            # French
            'documentation', 'manuel', 'guide', 'instruction'
        ]
        
        troubleshooting_keywords = [
            # Russian
            'проблем', 'ошибк', 'баг', 'исправ', 'решени', 'отладк',
            # English
            'problem', 'error', 'bug', 'fix', 'solution', 'troubleshoot', 'debug',
            # French
            'problème', 'erreur', 'bug', 'solution', 'dépannage'
        ]

        if any(word in question_lower for word in code_review_keywords):
            return "code_review"
        if any(word in question_lower for word in architecture_keywords):
            return "architecture"
        if any(word in question_lower for word in documentation_keywords):
            return "documentation"
        if any(word in question_lower for word in troubleshooting_keywords):
            return "troubleshooting"

        # Multilingual categories
        translation_keywords = [
            # Russian
            'перевод', 'переведи', 'translate', 'на язык',
            # English
            'translate', 'translation', 'convert to', 'in language',
            # French
            'traduire', 'traduction', 'en langue'
        ]
        
        localization_keywords = [
            # Russian
            'локализац', 'адаптац', 'регион', 'культур',
            # English
            'localization', 'localize', 'adaptation', 'cultural',
            # French
            'localisation', 'adaptation', 'culturel'
        ]

        if any(word in question_lower for word in translation_keywords):
            return "translation"
        if any(word in question_lower for word in localization_keywords):
            return "localization"

        # Basic categories
        post_keywords = [
            # Russian
            'пост', 'социальн', 'instagram', 'facebook', 'телеграм', 'vk',
            # English
            'post', 'social', 'social media', 'instagram', 'facebook', 'twitter',
            # French
            'post', 'social', 'réseaux sociaux'
        ]
        
        plan_keywords = [
            # Russian
            'план', 'планир', 'расписание', 'график', 'схема', 'стратегия',
            # English
            'plan', 'planning', 'schedule', 'strategy', 'roadmap',
            # French
            'plan', 'planification', 'stratégie', 'calendrier'
        ]
        
        article_keywords = [
            # Russian
            'статья', 'обзор', 'анализ', 'исследование', 'гайд',
            # English
            'article', 'review', 'analysis', 'research', 'guide',
            # French
            'article', 'revue', 'analyse', 'recherche', 'guide'
        ]

        if any(word in question_lower for word in post_keywords):
            return "post"
        if any(word in question_lower for word in plan_keywords):
            return "plan"
        if any(word in question_lower for word in article_keywords):
            return "article"
            
        # Check for specified word count (usually articles)
        word_count_keywords = ['слов', '500', '1000', '1500', '2000', 'words', 'mots']
        if any(word in question_lower for word in word_count_keywords):
            return "article"
        
        return "general"

    def create_enhanced_prompt(self, question: str, content_type: str) -> str:
        """Создает улучшенный промпт для модели"""
        system_prompt = self.system_prompts.get(content_type, self.system_prompts["general"])
        
        # SPECIAL HANDLING FOR TRANSLATIONS
        if content_type == "translation":
            # Extract text after colon for translation
            colon_index = question.find(':')
            if colon_index != -1:
                text_to_translate = question[colon_index + 1:].strip()
                
                # Determine target language
                if 'английский' in question.lower() or 'english' in question.lower():
                    return f"Translate to English: {text_to_translate}"
                elif 'русский' in question.lower() or 'russian' in question.lower():
                    return f"Translate to Russian: {text_to_translate}"
                elif 'французский' in question.lower() or 'french' in question.lower():
                    return f"Translate to French: {text_to_translate}"
                else:
                    return f"Translate: {text_to_translate}"
            else:
                return system_prompt + "\n\n" + question
        
        # For other content types use full prompt
        # Add current date context
        current_date = datetime.now().strftime("%d.%m.%Y")
        
        # Check if request has length limitations
        length_instructions = ""
        question_lower = question.lower()
        
        # Determine request language
        def detect_language(text):
            english_words = ['the', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'write', 'your', 'opinion', 'modern', 'life', 'maximum', 'about', 'this', 'that', 'how', 'what', 'when', 'where', 'why', 'can', 'will', 'would', 'should', 'could']
            russian_words = ['и', 'в', 'на', 'с', 'по', 'для', 'от', 'до', 'при', 'что', 'как', 'когда', 'где', 'почему', 'можно', 'нужно', 'должен', 'напиши', 'твое', 'мнение', 'современный', 'жизнь', 'максимум', 'про', 'это', 'тот', 'который']
            
            text_lower = text.lower()
            english_count = sum(1 for word in english_words if word in text_lower)
            russian_count = sum(1 for word in russian_words if word in text_lower)
            
            if english_count > russian_count:
                return "ENGLISH"
            elif russian_count > english_count:
                return "RUSSIAN"
            else:
                # Check by characters
                if any(char in text for char in 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'):
                    return "RUSSIAN"
                return "ENGLISH"
        
        detected_language = detect_language(question)
        
        # Language instructions
        if detected_language == "ENGLISH":
            language_instruction = "\n\nLANGUAGE: RESPOND STRICTLY IN ENGLISH! The user wrote in English, so answer in English only."
        else:
            language_instruction = "\n\nЯЗЫК: ОТВЕЧАЙ СТРОГО НА РУССКОМ! Пользователь писал на русском, поэтому отвечай только на русском."
        
        # Determine length limitations from request
        if any(word in question_lower for word in ["maximum", "max", "не более", "максимум"]):
            # Search for numeric limitations
            
            # Search for number + unit of measurement
            number_pattern = r'(\d+)\s*(words?|слов[а-я]*|symbols?|символов|characters?|символ[а-я]*|знаков)'
            match = re.search(number_pattern, question_lower)
            
            if match:
                number = int(match.group(1))
                unit = match.group(2)
                
                if number >= 800:
                    if 'symbol' in unit or 'символ' in unit or 'character' in unit or 'знак' in unit:
                        if detected_language == "ENGLISH":
                            length_instructions = f"\n\nLENGTH RESTRICTION: Create a response with NO MORE than {number} CHARACTERS (this is very important!). Count every character including spaces!"
                        else:
                            length_instructions = f"\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай ответ не более {number} СИМВОЛОВ (это очень важно!). Считай каждый символ включая пробелы!"
                    else:
                        if detected_language == "ENGLISH":
                            length_instructions = f"\n\nLENGTH RESTRICTION: Create a response of approximately {number-200}-{number} words. This is important!"
                        else:
                            length_instructions = f"\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай ответ объемом примерно {number-200}-{number} слов. Это важно!"
                elif number >= 400:
                    if 'symbol' in unit or 'символ' in unit or 'character' in unit or 'знак' in unit:
                        if detected_language == "ENGLISH":
                            length_instructions = f"\n\nLENGTH RESTRICTION: Create a response with NO MORE than {number} CHARACTERS. Be concise!"
                        else:
                            length_instructions = f"\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай ответ не более {number} СИМВОЛОВ. Будь кратким!"
                    else:
                        if detected_language == "ENGLISH":
                            length_instructions = f"\n\nLENGTH RESTRICTION: Create a response of approximately {number-100}-{number} words."
                        else:
                            length_instructions = f"\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай ответ объемом примерно {number-100}-{number} слов."
                else:
                    if detected_language == "ENGLISH":
                        length_instructions = f"\n\nLENGTH RESTRICTION: Create a brief response up to {number} {'characters' if 'symbol' in unit or 'символ' in unit else 'words'}."
                    else:
                        length_instructions = f"\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай краткий ответ до {number} {'символов' if 'symbol' in unit or 'символ' in unit else 'слов'}."
            else:
                # Fallback for general words
                if any(word in question_lower for word in ["1000 words", "1000 слов", "тысяча слов"]):
                    length_instructions = "\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай ответ объемом примерно 800-1000 слов. Это важно!"
                elif any(word in question_lower for word in ["500 words", "500 слов"]):
                    length_instructions = "\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай ответ объемом примерно 400-500 слов."
                elif any(word in question_lower for word in ["короткий", "кратко"]):
                    length_instructions = "\n\nОГРАНИЧЕНИЕ ДЛИНЫ: Создай краткий ответ до 200 слов."
        
        # Add general limitation for long requests
        if not length_instructions and len(question) > 100:
            if detected_language == "ENGLISH":
                length_instructions = "\n\nFor readability, try to stay within 800-1000 words unless specified otherwise."
            else:
                length_instructions = "\n\nДля удобства чтения старайся не превышать 800-1000 слов, если не указано иное."

        enhanced_prompt = f"""{system_prompt}{language_instruction}{length_instructions}

ТЕКУЩАЯ ДАТА: {current_date}

ЗАПРОС ПОЛЬЗОВАТЕЛЯ: {question}

Создай качественный ответ, следуя всем правилам выше. Будь креативным и полезным!"""

        return enhanced_prompt

    def generate_meeting_schedule(self, question: str) -> str:
        """Генерирует конкретное расписание встреч с датами"""
        
        # Parse weekday from question
        weekdays = {
            'понедельник': 0, 'вторник': 1, 'среда': 2, 
            'четверг': 3, 'пятница': 4, 'суббота': 5, 'воскресенье': 6
        }
        
        question_lower = question.lower()
        target_weekday = None
        for day_name, day_num in weekdays.items():
            if day_name in question_lower:
                target_weekday = day_num
                break
        
        if target_weekday is None:
            target_weekday = 0  # Default Monday
        
        # Determine end month
        end_month = 11  # November by default
        if 'декабр' in question_lower:
            end_month = 12
        elif 'октябр' in question_lower:
            end_month = 10
        elif 'сентябр' in question_lower:
            end_month = 9
        
        # Start from current date (August 4, 2025)
        current_date = date(2025, 8, 4)  # Today is Monday
        meetings = []
        
        # Find first needed weekday (if not today)
        if current_date.weekday() != target_weekday:
            days_ahead = target_weekday - current_date.weekday()
            if days_ahead <= 0:  # Target day already passed this week
                days_ahead += 7
            current_date = current_date + timedelta(days=days_ahead)
        
        # Generate meetings until end of specified month
        while current_date.month <= end_month and current_date.year == 2025:
            # Month name in Russian
            month_names = {
                8: "августа", 9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"
            }
            month_name = month_names.get(current_date.month, "")
            
            # Weekday name in Russian
            day_names = {
                0: "Понедельник", 1: "Вторник", 2: "Среда", 
                3: "Четверг", 4: "Пятница", 5: "Суббота", 6: "Воскресенье"
            }
            day_name = day_names.get(current_date.weekday(), "")
            
            meetings.append(f"{day_name}, {current_date.day} {month_name}")
            current_date += timedelta(days=7)  # Next week
        
        # Format response
        day_name_target = list(weekdays.keys())[target_weekday].capitalize()
        schedule_text = "\n".join([f"📅 **{meeting}**" for meeting in meetings])
        
        result = f"""📅 **РАСПИСАНИЕ ВСТРЕЧ ПО {day_name_target.upper()}АМ ДО НОЯБРЯ**

{schedule_text}

**Всего встреч:** {len(meetings)}
**Период:** с 4 августа по ноябрь 2025"""

        return result

    async def generate_ai_content(self, question: str) -> str:
        """Генерирует контент с помощью Ollama"""
        try:
            # Determine content type
            content_type = self.detect_content_type(question)
            logger.info(f"Detected content type: {content_type}")
            
            # Use special function for calendar requests
            if content_type == "schedule":
                return self.generate_meeting_schedule(question)
            
            # Create enhanced prompt
            prompt = self.create_enhanced_prompt(question, content_type)
            
            # Model settings
            model_options = {
                "temperature": 0.8,  # Creativity
                "top_p": 0.9,        # Diversity
                "max_tokens": 2000,  # Maximum length
                "repeat_penalty": 1.1  # Avoid repetitions
            }
            
            # Use main model by default
            model_to_use = self.model_name
            
            # Use MAXIMALLY strict settings for translations
            if content_type == "translation":
                # SMART limits based on source text length
                source_text_length = len(question)
                if source_text_length > 800:  # Very long text
                    max_tokens = 600
                elif source_text_length > 400:  # Long text  
                    max_tokens = 400
                elif source_text_length > 200:  # Medium text
                    max_tokens = 250
                else:  # Short text
                    max_tokens = 150
                    
                model_options = {
                    "temperature": 0.0,   # FULL determinism
                    "top_p": 0.05,        # EXTREMELY conservative sampling 
                    "max_tokens": max_tokens,
                    "repeat_penalty": 1.0,  # No penalty for repetitions
                    "top_k": 1           # Only most probable token
                    # Remove stop - let it translate completely
                }
                
                # Use main model for translations
                model_to_use = self.model_name
            
            data = {
                "model": model_to_use,
                "prompt": prompt,
                "stream": False,
                "options": model_options
            }
            
            # Set timeout based on content type and request length
            if content_type == "translation":
                # Use more conservative time settings for translations
                if len(question) > 500:  # Very long text
                    timeout_seconds = 240  # 4 minutes
                elif len(question) > 200:  # Long text
                    timeout_seconds = 120  # 2 minutes
                else:  # Short text
                    timeout_seconds = 45   # 45 seconds
            else:
                timeout_seconds = 300  # 5 minutes for other content
            
            # Send request to Ollama
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.ollama_url}/api/generate",
                    json=data,
                    timeout=aiohttp.ClientTimeout(total=timeout_seconds)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        content = result.get('response', '').strip()
                        
                        if content:
                            logger.info(f"Generated {len(content)} characters of content")
                            return content
                        else:
                            return "Извините, не удалось сгенерировать ответ. Попробуйте переформулировать вопрос."
                    else:
                        logger.error(f"Ollama API error: {response.status}")
                        return "❌ Ошибка подключения к AI модели. Проверьте, что Ollama запущен."
                        
        except asyncio.TimeoutError:
            logger.error("Timeout while generating AI content")
            return "⏱️ Превышено время ожидания. AI модель слишком долго обрабатывает запрос."
        except Exception as e:
            logger.error(f"Error generating AI content: {e}")
            return f"❌ Ошибка генерации контента: {str(e)}"

    async def fallback_response(self, question: str) -> str:
        """Резервный ответ если AI недоступен с поддержкой многоязычности"""
        
        # Determine request language
        question_lower = question.lower()
        
        # Check for English language
        english_words = ['the', 'and', 'or', 'but', 'with', 'for', 'from', 'your', 'write', 'opinion', 'modern', 'life', 'maximum', 'words']
        is_english = any(word in question_lower for word in english_words)
        
        # Check for French language  
        french_words = ['le', 'la', 'les', 'de', 'du', 'des', 'et', 'ou', 'pour', 'avec', 'sur', 'écris', 'article', 'tendances']
        is_french = any(word in question_lower for word in french_words)
        
        if is_english:
            return f"""🤖 **AI Temporarily Unavailable**

Your request: "{question[:100]}{'...' if len(question) > 100 else ''}"

Unfortunately, I cannot process your request with AI right now. Possible reasons:
• Ollama is not running
• Model is not loaded
• Technical issues
• Timeout occurred

Please try:
1. Restart Ollama: `ollama serve`
2. Check available models: `ollama list`
3. Try again in a few minutes
4. Use a shorter request

Sorry for the inconvenience! 🙏"""
        
        elif is_french:
            return f"""🤖 **IA temporairement indisponible**

Votre demande: "{question[:100]}{'...' if len(question) > 100 else ''}"

Malheureusement, je ne peux pas traiter votre demande avec l'IA en ce moment. Raisons possibles:
• Ollama n'est pas en cours d'exécution
• Le modèle n'est pas chargé
• Problèmes techniques
• Délai d'attente dépassé

Veuillez essayer:
1. Redémarrer Ollama: `ollama serve`
2. Vérifier les modèles: `ollama list`
3. Réessayer dans quelques minutes
4. Utiliser une demande plus courte

Désolé pour la gêne! 🙏"""
        
        else:
            # Russian by default
            return f"""🤖 **AI временно недоступен**

Ваш запрос: "{question[:100]}{'...' if len(question) > 100 else ''}"

К сожалению, сейчас не могу обработать ваш запрос с помощью AI. Возможные причины:
• Ollama не запущен
• Модель не загружена
• Технические проблемы
• Превышен таймаут

Попробуйте:
1. Перезапустить Ollama: `ollama serve`
2. Проверить доступность модели: `ollama list`
3. Повторить запрос через несколько минут
4. Использовать более короткий запрос

Приношу извинения за неудобства! 🙏"""

# Create bot instance
bot = SmartAIBot()

@bot.command(name='ask')
async def ask_ai(ctx, *, question: str):
    """Smart AI command - генерирует уникальный контент"""
    user_id = str(ctx.author.id)
    
    # CRITICAL BLOCK - one request per user
    request_key = f"{user_id}:{hash(question)}"
    
    # ATOMIC CHECK with blocking
    async with bot.request_lock:
        if request_key in bot.active_requests:
            logger.info(f"Request already processing for {user_id}, ignoring duplicate")
            return
        
        # Register active request
        bot.active_requests.add(request_key)
    
    try:
        async with ctx.typing():
            logger.info(f"Processing AI request from {user_id}: {question[:100]}...")
            
            # Generate content using AI
            response = await bot.generate_ai_content(question)
            
            # СПЕЦИАЛЬНАЯ ОБРАБОТКА ДЛЯ ПЕРЕВОДОВ
            if bot.detect_content_type(question) == "translation":
                # Extract only clean translation, remove extra text
                response = response.strip()
                
                # Remove typical AI phrases it adds
                unwanted_phrases = [
                    "Here is the translation:",
                    "Вот перевод:",
                    "Translation:",
                    "Перевод:",
                    "The translation is:",
                    "English translation:",
                    "Russian translation:",
                    "French translation:",
                    "Английский перевод:",
                    "Русский перевод:",
                    "Французский перевод:"
                ]
                
                # Remove unwanted phrases
                for phrase in unwanted_phrases:
                    if response.lower().startswith(phrase.lower()):
                        response = response[len(phrase):].strip()
                        break
                
                # If quotes remain at start/end - remove them
                if (response.startswith('"') and response.endswith('"')) or \
                   (response.startswith("'") and response.endswith("'")):
                    response = response[1:-1].strip()
                
                # Remove extra characters at start
                while response and response[0] in ":-.,!? ":
                    response = response[1:].strip()
                
                logger.info(f"Cleaned translation result: {len(response)} characters")
            
            # If AI unavailable, use fallback
            if response.startswith("❌") or response.startswith("⏱️"):
                response = await bot.fallback_response(question)
            
            # ПРИНУДИТЕЛЬНОЕ ОГРАНИЧЕНИЕ ДЛИНЫ
            # Extract limit from original user request
            user_length_limit, detected_language = extract_length_limit(question)
            
            if user_length_limit:
                logger.info(f"Applying strict length limit: {user_length_limit} characters")
                response = enforce_length_limit(response, user_length_limit, detected_language)
            
            # Save to memory
            await bot.memory_manager.add_message(user_id, question, response)
            
            # ATOMIC SEND - only one response
            try:
                if len(response) > 1800:  # Use smart splitting for long responses
                    chunks = split_long_response(response)
                    for i, chunk in enumerate(chunks):
                        if i == 0:
                            await ctx.reply(chunk)
                        else:
                            await ctx.send(chunk)
                        if i < len(chunks) - 1:  # Add delay between parts
                            await asyncio.sleep(1)
                else:
                    # Use normal formatting for short responses
                    formatted_response = format_ai_response(response)
                    await ctx.reply(formatted_response)
            except Exception as format_error:
                logger.error(f"Error formatting response: {format_error}")
                # Fallback to simple response
                await ctx.reply(f"🧠 **Smart AI:**\n\n{response[:1800]}{'...' if len(response) > 1800 else ''}")
                
    except Exception as e:
        logger.error(f"Error in ask_ai: {e}")
        await ctx.reply(f"❌ **Ошибка:** {str(e)}")
    
    finally:
        # MANDATORY CLEANUP - release lock
        async with bot.request_lock:
            bot.active_requests.discard(request_key)

@bot.command(name='model')
async def change_model(ctx, *, model_name: str = None):
    """Изменить AI модель"""
    if not model_name:
        await ctx.reply(f"🤖 **Текущая модель:** {bot.model_name}\n\nДля смены используйте: `!model <название>`")
        return
    
    old_model = bot.model_name
    bot.model_name = model_name
    await ctx.reply(f"✅ **Модель изменена**\n\nС `{old_model}` на `{model_name}`")

@bot.command(name='status')
async def status(ctx):
    """Статус AI системы"""
    try:
        # Check Ollama availability
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{bot.ollama_url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as response:
                if response.status == 200:
                    data = await response.json()
                    models = [model['name'] for model in data.get('models', [])]
                    
                    embed = discord.Embed(
                        title="🧠 Smart AI Status",
                        color=0x00ff00,
                        timestamp=datetime.utcnow()
                    )
                    
                    embed.add_field(
                        name="🟢 Ollama Status",
                        value="Подключен и готов к работе",
                        inline=False
                    )
                    
                    embed.add_field(
                        name="🤖 Текущая модель",
                        value=bot.model_name,
                        inline=True
                    )
                    
                    embed.add_field(
                        name="📋 Доступные модели",
                        value="\n".join(models) if models else "Нет моделей",
                        inline=True
                    )
                    
                    await ctx.send(embed=embed)
                else:
                    await ctx.reply("🔴 **Ollama недоступен**\n\nПроверьте, что Ollama запущен: `ollama serve`")
    except Exception as e:
        await ctx.reply(f"❌ **Ошибка проверки статуса:** {str(e)}")

@bot.command(name='help')
async def help_command(ctx):
    """Показать справку на русском языке"""
    embed = format_help_command('ru')
    await ctx.send(embed=embed)

@bot.command(name='helpen')
async def help_command_en(ctx):
    """Show help in English"""
    embed = format_help_command('en')
    await ctx.send(embed=embed)

@bot.command(name='lang')
async def language_command(ctx, language: str = None):
    """Сменить язык интерфейса / Change interface language"""
    if language is None:
        embed = discord.Embed(
            title="🌐 Language Selection / Выбор языка",
            description="Choose your interface language / Выберите язык интерфейса:",
            color=0x3498db
        )
        embed.add_field(
            name="Available languages / Доступные языки:",
            value="`!lang ru` - Русский интерфейс\n`!lang en` - English interface",
            inline=False
        )
        await ctx.send(embed=embed)
        return
    
    language = language.lower()
    if language in ['ru', 'en']:
        user_id = str(ctx.author.id)
        if set_user_language(user_id, language):
            if language == 'ru':
                await ctx.send("✅ Язык интерфейса изменен на русский!")
            else:
                await ctx.send("✅ Interface language changed to English!")
        else:
            await ctx.send("❌ Ошибка при изменении языка / Error changing language")
    else:
        await ctx.send("❌ Неподдерживаемый язык. Используйте: `!lang ru` или `!lang en`\n❌ Unsupported language. Use: `!lang ru` or `!lang en`")

@bot.command(name='categories')
async def categories_command(ctx):
    """Показать все доступные категории контента"""
    embed = discord.Embed(
        title="📋 Категории контента Smart AI",
        description="Полный список поддерживаемых типов контента:",
        color=0x9b59b6
    )
    
    embed.add_field(
        name="📊 Аналитические (IT/Tech)",
        value="🔥 **trends** - Анализ трендов в IT\n"
              "🔮 **forecast** - Прогнозы развития индустрии\n"
              "⚖️ **comparison** - Сравнительные обзоры\n"
              "📈 **research** - Исследования рынка",
        inline=False
    )
    
    embed.add_field(
        name="🎨 Креативные",
        value="🎬 **scenario** - Сценарии для видео/презентаций\n"
              "💡 **naming** - Названия проектов/компаний\n"
              "✨ **slogan** - Рекламные слоганы\n"
              "📖 **story** - Storytelling для брендов",
        inline=False
    )
    
    embed.add_field(
        name="💻 Технические",
        value="🔍 **code_review** - Анализ программного кода\n"
              "🏗️ **architecture** - Схемы систем\n"
              "📚 **documentation** - Техническая документация\n"
              "🛠️ **troubleshooting** - Решение проблем",
        inline=False
    )
    
    embed.add_field(
        name="🌐 Многоязычные",
        value="🔄 **translation** - Переводы на разные языки\n"
              "🌍 **localization** - Локализация под регионы",
        inline=False
    )
    
    embed.add_field(
        name="📝 Базовые",
        value="📱 **post** - Посты для соцсетей\n"
              "📋 **plan** - Планы и стратегии\n"
              "📰 **article** - Статьи и обзоры\n"
              "📅 **schedule** - Расписания встреч\n"
              "💬 **general** - Общие вопросы",
        inline=False
    )
    
    embed.set_footer(text="Бот автоматически определяет категорию по ключевым словам")
    await ctx.send(embed=embed)

@bot.command(name='demo')
async def demo_command(ctx):
    """Показать демо примеры всех возможностей"""
    await ctx.send("🚀 **Smart Discord Bot Features Demonstration**\n\nStarting examples for each category...")
    
    demo_examples = [
        ("📊 IT Тренды", "!ask Топ-5 технологических трендов 2025 года"),
        ("🔮 Прогноз", "!ask Прогноз развития квантовых компьютеров"),
        ("⚖️ Сравнение", "!ask MacBook Pro vs Surface Laptop сравнение"),
        ("🎬 Сценарий", "!ask Сценарий презентации мобильного приложения"),
        ("💡 Нейминг", "!ask Название для AI-помощника"),
        ("✨ Слоган", "!ask Слоган для облачного сервиса"),
        ("🔍 Код-ревью", "!ask Проанализируй качество этого Python кода"),
        ("🌐 Многоязычность", "!ask Write a brief review of modern smartphones"),
    ]
    
    for category, example in demo_examples:
        embed = discord.Embed(
            title=f"{category}",
            description=f"**Пример команды:**\n```{example}```",
            color=0x00ff00
        )
        await ctx.send(embed=embed)
        await asyncio.sleep(2)  # Pause between examples
    
    await ctx.send("✅ **Демонстрация завершена!** Попробуйте любой из примеров выше.")

@bot.command(name='examples')
async def examples_command(ctx):
    """Примеры запросов для каждой категории"""
    examples_text = """
🔥 **IT Тренды:**
• `!ask Какие технологии будут популярны в 2025?`
• `!ask What are the hottest tech trends right now?`

🔮 **Прогнозы:**
• `!ask Прогноз развития искусственного интеллекта`
• `!ask Future of quantum computing predictions`

⚖️ **Сравнения:**
• `!ask iPhone 15 vs Samsung Galaxy S24 сравнение`
• `!ask Compare Intel vs AMD processors 2025`

📈 **Исследования:**
• `!ask Статистика рынка электромобилей`
• `!ask Market research on tablet sales data`

🎬 **Сценарии:**
• `!ask Сценарий презентации нового продукта`
• `!ask Script for tech product demo video`

💡 **Нейминг:**
• `!ask Название для IT-стартапа`
• `!ask Name for a mobile app development company`

✨ **Слоганы:**
• `!ask Слоган для облачного сервиса`
• `!ask Tagline for travel app`

📖 **Истории брендов:**
• `!ask История успеха tech стартапа`
• `!ask Brand story for innovative software company`

🔍 **Код-ревью:**
• `!ask Проанализируй этот Python код: def hello():`
• `!ask Review this JavaScript function for improvements`

🏗️ **Архитектура:**
• `!ask Схема микросервисной архитектуры`
• `!ask Design architecture for scalable web app`

📚 **Документация:**
• `!ask Техническая документация для REST API`
• `!ask Write documentation for Python library`

🛠️ **Траблшутинг:**
• `!ask Решение проблемы с Docker контейнером`
• `!ask Troubleshoot MySQL connection issues`

🔄 **Переводы:**
• `!ask Переведи на английский: Привет, как дела?`
• `!ask Translate to French: Hello, how are you?`

🌍 **Локализация:**
• `!ask Адаптируй контент для европейского рынка`
• `!ask Localize this app description for Japan`
"""
    
    # Split into parts due to Discord limit
    chunks = [examples_text[i:i+1900] for i in range(0, len(examples_text), 1900)]
    
    for i, chunk in enumerate(chunks):
        if i == 0:
            await ctx.send(f"📋 **Примеры запросов для всех категорий:**\n```{chunk}```")
        else:
            await ctx.send(f"```{chunk}```")
        await asyncio.sleep(1)

if __name__ == "__main__":
    from config import Config
    
    try:
        bot.run(Config.DISCORD_TOKEN)
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        print("❌ Ошибка запуска бота. Проверьте токен Discord в .env файле")
