# Makefile for Discord AI Assistant

.PHONY: help install setup start test clean check status

# Цвета для вывода
GREEN=\033[0;32m
YELLOW=\033[1;33m
RED=\033[0;31m
NC=\033[0m # No Color

help: ## Показать справку
	@echo "$(GREEN)Discord AI Assistant - Команды разработки$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Установить зависимости
	@echo "$(YELLOW)Установка зависимостей...$(NC)"
	pip install -r requirements.txt
	@echo "$(GREEN)Зависимости установлены!$(NC)"

setup: ## Первоначальная настройка проекта
	@echo "$(YELLOW)Настройка проекта...$(NC)"
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "$(GREEN)Создан файл .env из примера$(NC)"; \
		echo "$(RED)⚠️  Не забудьте настроить .env файл!$(NC)"; \
	else \
		echo "$(GREEN)Файл .env уже существует$(NC)"; \
	fi
	@mkdir -p logs data
	@echo "$(GREEN)Созданы необходимые директории$(NC)"

start: ## Запустить бота
	@echo "$(YELLOW)Запуск Discord AI Assistant...$(NC)"
	python launcher.py

dev: ## Запустить в режиме разработки
	@echo "$(YELLOW)Запуск в режиме разработки...$(NC)"
	python bot.py

test: ## Запустить тесты
	@echo "$(YELLOW)Тестирование компонентов...$(NC)"
	python -c "from utils.helpers import test_ollama_connection; import asyncio; print(asyncio.run(test_ollama_connection()))"

check: ## Проверить систему
	@echo "$(YELLOW)Проверка системы...$(NC)"
	python -c "from launcher import check_python_version, check_dependencies, check_env_file; check_python_version(); check_dependencies(); check_env_file()"

status: ## Проверить статус Ollama
	@echo "$(YELLOW)Проверка статуса Ollama...$(NC)"
	@curl -s http://localhost:11434/api/tags > /dev/null && echo "$(GREEN)✅ Ollama доступен$(NC)" || echo "$(RED)❌ Ollama недоступен$(NC)"

models: ## Показать доступные модели
	@echo "$(YELLOW)Доступные модели Ollama:$(NC)"
	@curl -s http://localhost:11434/api/tags | python -m json.tool | grep '"name"' || echo "$(RED)❌ Ollama недоступен$(NC)"

clean: ## Очистить временные файлы
	@echo "$(YELLOW)Очистка временных файлов...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.log" -delete
	@echo "$(GREEN)Очистка завершена!$(NC)"

reset-memory: ## Сбросить память бота
	@echo "$(YELLOW)Сброс памяти бота...$(NC)"
	@echo "{}" > data/memory.json
	@echo "$(GREEN)Память сброшена!$(NC)"

logs: ## Показать логи
	@echo "$(YELLOW)Последние логи:$(NC)"
	@if [ -f logs/bot.log ]; then tail -20 logs/bot.log; else echo "$(RED)Логи не найдены$(NC)"; fi

# Ollama команды
ollama-install: ## Установить Ollama (macOS)
	@echo "$(YELLOW)Установка Ollama...$(NC)"
	curl -fsSL https://ollama.ai/install.sh | sh

ollama-models: ## Установить рекомендуемые модели
	@echo "$(YELLOW)Установка рекомендуемых моделей...$(NC)"
	ollama pull mistral
	ollama pull phi
	@echo "$(GREEN)Модели установлены!$(NC)"

ollama-start: ## Запустить Ollama
	@echo "$(YELLOW)Запуск Ollama...$(NC)"
	ollama serve

# Docker команды (для будущего использования)
docker-build: ## Собрать Docker образ
	@echo "$(YELLOW)Сборка Docker образа...$(NC)"
	# docker build -t discord-ai-assistant .

docker-run: ## Запустить в Docker
	@echo "$(YELLOW)Запуск в Docker...$(NC)"
	# docker run -d --name discord-ai-bot discord-ai-assistant

# Полная установка
full-setup: setup install ollama-models ## Полная установка проекта
	@echo "$(GREEN)Полная установка завершена!$(NC)"
	@echo "$(YELLOW)Следующие шаги:$(NC)"
	@echo "1. Настройте .env файл с Discord токеном"
	@echo "2. Запустите: make start"

# Информация о проекте
info: ## Показать информацию о проекте
	@echo "$(GREEN)Discord AI Assistant$(NC)"
	@echo "Версия: 1.0.0"
	@echo "Автор: Your Name"
	@echo "GitHub: https://github.com/your-username/discord-ai-assistant"
	@echo ""
	@echo "$(YELLOW)Статус компонентов:$(NC)"
	@python --version 2>/dev/null && echo "✅ Python" || echo "❌ Python"
	@pip show discord.py >/dev/null 2>&1 && echo "✅ Discord.py" || echo "❌ Discord.py"
	@curl -s http://localhost:11434/api/tags >/dev/null 2>&1 && echo "✅ Ollama" || echo "❌ Ollama"
	@[ -f .env ] && echo "✅ .env файл" || echo "❌ .env файл"
