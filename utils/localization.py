"""
Localization system for Smart Discord Bot
Supports Russian and English interface languages
"""

LANGUAGES = {
    'ru': {
        'help_title': '🧠 Smart Discord Bot - Полное руководство',
        'help_description': 'Многофункциональный AI-бот с поддержкой 15+ типов контента и многоязычности',
        'basic_commands': '🤖 Основные команды',
        'basic_commands_text': '!ask <вопрос> - Задать вопрос AI (на русском/английском/французском)\n!demo - Показать примеры всех возможностей\n!categories - Список всех категорий контента\n!help - Это сообщение\n!helpen - Help in English\n!status - Статус AI системы',
        'it_analytics': '📊 IT Аналитика',
        'it_analytics_text': '• Тренды: !ask Какие технологии популярны в 2025?\n• Прогнозы: !ask Прогноз развития AI на ближайшие 5 лет\n• Сравнения: !ask iPhone vs Samsung Galaxy сравнение\n• Исследования: !ask Статистика рынка процессоров AMD vs Intel',
        'creative': '🎨 Креатив',
        'creative_text': '• Сценарии: !ask Сценарий презентации нового приложения\n• Нейминг: !ask Название для IT-стартапа\n• Слоганы: !ask Слоган для мобильного приложения\n• Истории: !ask История бренда для tech компании',
        'technical': '💻 Техническое',
        'technical_text': '• Код-ревью: !ask Проанализируй этот код на Python\n• Архитектура: !ask Схема микросервисной архитектуры\n• Документация: !ask Техническая документация для API\n• Траблшутинг: !ask Решение проблемы с Docker',
        'multilang': '🌐 Многоязычность',
        'multilang_text': '• Русский: !ask Создай пост про новый iPhone\n• English: !ask Write your opinion on AI in modern life\n• Français: !ask Écris un article sur les tendances tech\n• Переводы: !ask Переведи на английский: Привет мир!',
        'settings': '⚙️ Настройки',
        'settings_text': '!model [название] - Сменить AI модель\n!examples - Примеры запросов для каждой категории\n!lang [ru/en] - Сменить язык интерфейса',
        'footer': 'Smart Discord Bot | 15+ типов контента | Многоязычная поддержка'
    },
    'en': {
        'help_title': '🧠 Smart Discord Bot - Complete Guide',
        'help_description': 'Multifunctional AI bot with 15+ content types and multilingual support',
        'basic_commands': '🤖 Basic Commands',
        'basic_commands_text': '!ask <question> - Ask AI a question (Russian/English/French)\n!demo - Show examples of all capabilities\n!categories - List all content categories\n!help - This message in Russian\n!helpen - This message\n!status - AI system status',
        'it_analytics': '📊 IT Analytics',
        'it_analytics_text': '• Trends: !ask What technologies are popular in 2025?\n• Forecasts: !ask AI development forecast for next 5 years\n• Comparisons: !ask iPhone vs Samsung Galaxy comparison\n• Research: !ask AMD vs Intel processor market statistics',
        'creative': '🎨 Creative',
        'creative_text': '• Scripts: !ask Script for new app presentation\n• Naming: !ask Name for IT startup\n• Slogans: !ask Slogan for mobile app\n• Stories: !ask Brand story for tech company',
        'technical': '💻 Technical',
        'technical_text': '• Code review: !ask Analyze this Python code\n• Architecture: !ask Microservices architecture scheme\n• Documentation: !ask Technical API documentation\n• Troubleshooting: !ask Docker problem solution',
        'multilang': '🌐 Multilingual',
        'multilang_text': '• Russian: !ask Создай пост про новый iPhone\n• English: !ask Write your opinion on AI in modern life\n• French: !ask Écris un article sur les tendances tech\n• Translation: !ask Translate to English: Привет мир!',
        'settings': '⚙️ Settings',
        'settings_text': '!model [name] - Change AI model\n!examples - Request examples for each category\n!lang [ru/en] - Change interface language',
        'footer': 'Smart Discord Bot | 15+ content types | Multilingual support'
    }
}

def get_text(language: str, key: str) -> str:
    """Get localized text by language and key"""
    if language not in LANGUAGES:
        language = 'ru'  # Default to Russian
    
    return LANGUAGES[language].get(key, LANGUAGES['ru'].get(key, key))

def set_user_language(user_id: str, language: str) -> bool:
    """Set user's preferred language (placeholder for future database implementation)"""
    # For now, just validate language
    if language in LANGUAGES:
        # In future, this would save to database/config file
        return True
    return False
