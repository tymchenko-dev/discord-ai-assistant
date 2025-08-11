# Smart Discord Bot
Professional Discord AI bot with support for 15+ content types and multilingual capabilities (Russian, English, French).

![Status](https://img.shields.io/badge/Status-Production_Ready-green)
## 🙋 Author

![Discord.py](https://img.shields.io/badge/Discord.py-2.5+-purple)
![AI](https://img.shields.io/badge/AI-Ollama_Mistral-orange)
![Multilingual](https://img.shields.io/badge/Multilingual-RU_EN_FR-green)

<div align="center">

## 🚀 Features

### 📊 IT Analytics
- **Trends** - Technology trend analysis and market insights
- **Forecasts** - IT industry development predictions  
- **Comparisons** - Technology and product comparisons
- **Research** - Market statistics and competitive analysis

### 🎨 Creative Content
- **Scenarios** - Video/presentation scripts and storylines
- **Naming** - Project/company naming and branding
- **Slogans** - Advertising phrases and marketing copy
- **Stories** - Brand storytelling and content creation

### 💻 Technical Support

# Smart Discord Bot

A professional, multilingual Discord bot powered by local AI models. Supports 15+ content categories, advanced conversation memory, and seamless language switching (Russian, English, French).

<img alt="Status" src="https://img.shields.io/badge/Status-Production_Ready-green">
<img alt="Python" src="https://img.shields.io/badge/Python-3.9+-blue">
<img alt="Discord.py" src="https://img.shields.io/badge/Discord.py-2.5+-purple">
<img alt="AI" src="https://img.shields.io/badge/AI-Ollama_Mistral-orange">
<img alt="Multilingual" src="https://img.shields.io/badge/Multilingual-RU_EN_FR-green">

## 🙋 Author

**Vladyslav Tymchenko**  
Python Beginner | Telegram Bot Developer  
📫 [LinkedIn](https://www.linkedin.com/in/vladyslav-tymchenko-6686bb311/)

---

## Features

- **AI-powered responses** using local Ollama models (Mistral, Phi, Llama2, CodeLlama)
- **15+ content categories**: IT analytics, creative writing, technical support, translation, and more
- **Multilingual interface**: Russian, English, French
- **Automatic language detection** and contextual replies
- **Conversation memory**: stores user history in JSON
- **Rich Discord embeds** for help and responses
- **Easy model switching** via commands
- **Robust error handling and logging**
- **Docker support** for fast deployment

## Quick Start

1. **Clone the repository**
  ```bash
  git clone <repository-url>
  cd discord-ai-assistant
  ```

2. **Install dependencies**
  ```bash
  python -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```

3. **Configure environment**
  - Copy `.env.example` to `.env` and add your Discord token

4. **Setup Ollama AI**
  - Install Ollama: https://ollama.ai
  - Start Ollama server and pull desired model (e.g. `mistral:latest`)

5. **Run the bot**
  ```bash
  python smart_ai_bot.py
  ```

## 📸 Screenshots

Below are example screenshots of the bot in action:

| ![Screenshot 1](img/1.png) | ![Screenshot 2](img/2.png) |
|:-------------------------:|:-------------------------:|
| ![Screenshot 3](img/3.png) | ![Screenshot 4](img/4.png) |
|:-------------------------:|:-------------------------:|

## Usage

- `!ask <question>` — Ask the AI in any supported language
- `!help` / `!helpen` — Show help menu in Russian/English
- `!lang ru|en` — Switch interface language
- `!model <name>` — Change AI model
- `!categories` — List all content categories

## Architecture

```
discord-ai-assistant/
├── smart_ai_bot.py        # Main bot logic
├── config.py              # Configuration management
├── utils/
│   ├── memory.py          # Conversation memory
│   ├── formatting.py      # Message formatting & embeds
│   └── localization.py    # Multilingual support
├── data/
│   └── memory.json        # User conversation history
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
└── README.md              # Documentation
```

## AI Models Supported

- **mistral:latest** — General purpose
- **phi:latest** — Lightweight
- **llama2:latest** — Advanced reasoning
- **codellama:latest** — Code generation

## Docker Deployment

1. Build and run with Docker Compose:
  ```bash
  docker-compose up -d
  ```

2. Edit `.env` for your Discord token and model settings.

## Technologies

- Python 3.9+
- Discord.py 2.5+
- Ollama (local AI models)
- AsyncIO
- JSON for data storage
- Docker

## License

Distributed under the MIT License. See `LICENSE` for details.

---

**Created for portfolio and educational purposes.**

---
├── smart_ai_bot.py          # Main bot implementation  
