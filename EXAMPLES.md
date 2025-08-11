# Discord AI Assistant - Примеры использования

## 🎯 Основные команды

### Вопросы к AI
```
!ask Как дела?
!ask Расскажи анекдот
!ask Помоги с Python кодом
!ask Что такое машинное обучение?
```

### Управление памятью
```
!history          # Показать историю разговора
!reset            # Сбросить контекст
!clear            # То же что и reset
!stats            # Статистика бота
```

### Системные команды
```
!status           # Проверить статус Ollama
!models           # Список доступных моделей
!help             # Помощь
```

## 💬 Упоминания бота

Можно также упоминать бота в сообщении:

```
@AI Assistant привет!
@AI Assistant как дела?
@AI Assistant помоги с задачей
```

## 🔧 Примеры настройки

### Переменные окружения (.env)
```env
# Основные настройки
DISCORD_TOKEN=ваш_токен_здесь
COMMAND_PREFIX=!
BOT_NAME=AI Assistant

# Ollama настройки
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# Лимиты
MAX_MESSAGE_LENGTH=2000
MAX_MEMORY_MESSAGES=10
```

### Различные модели Ollama
```bash
# Быстрая и легкая модель
ollama pull phi

# Модель для кода
ollama pull codellama

# Более мощная модель
ollama pull llama2

# Многоязычная модель (рекомендуется)
ollama pull mistral
```

## 🎨 Кастомизация ответов

Боту можно задавать различные типы вопросов:

### Программирование
```
!ask Объясни что такое async/await в Python
!ask Как создать простой веб-сервер на Flask?
!ask Покажи пример использования list comprehension
```

### Общие знания
```
!ask Расскажи о космосе
!ask Как работает интернет?
!ask Что такое блокчейн простыми словами?
```

### Творчество
```
!ask Придумай короткую историю
!ask Помоги написать стихотворение
!ask Дай идеи для проекта
```

## 📊 Мониторинг

### Проверка статуса
```python
# В коде бота
@bot.command()
async def debug(ctx):
    memory_stats = await bot.memory_manager.get_memory_stats()
    await ctx.send(f"Пользователей в памяти: {memory_stats['total_users']}")
```

### Логи
Бот автоматически создает логи в консоли и файле `logs/bot.log`:
- Подключения к Discord
- Статус Ollama
- Ошибки API
- Статистика использования

## 🚀 Расширения

### Добавление новых команд
```python
@bot.command(name='weather')
async def weather_command(ctx, *, location: str):
    """Команда погоды (пример)"""
    response = f"🌤️ Погода в {location}: солнечно, +20°C"
    await ctx.send(response)
```

### Кастомные фильтры
```python
# В utils/helpers.py
class MessageFilter:
    BLOCKED_WORDS = ["спам", "реклама"]  # Добавьте свои слова
```

### Автоответы
```python
@bot.event
async def on_message(message):
    if "спасибо" in message.content.lower():
        await message.add_reaction("❤️")
    
    await bot.process_commands(message)
```

## 🔍 Troubleshooting

### Частые проблемы

#### 1. Бот не отвечает
```bash
# Проверить статус Ollama
curl http://localhost:11434/api/tags

# Перезапустить Ollama
ollama serve
```

#### 2. Ошибка токена Discord
- Проверьте файл `.env`
- Убедитесь что токен корректный
- Включите нужные Intents в Discord Developer Portal

#### 3. Модель не найдена
```bash
# Список установленных моделей
ollama list

# Установка модели
ollama pull mistral
```

### Полезные команды для разработки
```bash
# Проверка зависимостей
python launcher.py

# Запуск с подробными логами
PYTHONPATH=. python bot.py

# Тестирование Ollama
curl -X POST http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model":"mistral","prompt":"Привет!"}'
```
