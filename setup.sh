#!/bin/bash

echo "🚀 Быстрая установка Discord AI Assistant"
echo "========================================="

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python 3.8+"
    exit 1
fi

echo "✅ Python найден: $(python3 --version)"

# Создание виртуального окружения
echo "📦 Создание виртуального окружения..."
python3 -m venv venv

# Активация виртуального окружения
echo "🔄 Активация виртуального окружения..."
source venv/bin/activate

# Установка зависимостей
echo "📚 Установка зависимостей..."
pip install -r requirements.txt

# Проверка Ollama
echo "🔍 Проверка Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "✅ Ollama доступен"
else
    echo "⚠️ Ollama недоступен. Установите и запустите Ollama:"
    echo "   1. Скачайте с https://ollama.ai"
    echo "   2. Запустите: ollama serve"
    echo "   3. Установите модель: ollama pull mistral"
fi

# Создание .env файла
if [ ! -f .env ]; then
    echo "📝 Создание .env файла..."
    cp .env.example .env
    echo "⚠️ Не забудьте настроить .env файл с вашим Discord токеном!"
else
    echo "✅ .env файл уже существует"
fi

echo ""
echo "🎉 Установка завершена!"
echo "📋 Следующие шаги:"
echo "   1. Настройте .env файл с Discord токеном"
echo "   2. Убедитесь что Ollama запущен"
echo "   3. Запустите: python launcher.py"
