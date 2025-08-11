import os
from dotenv import load_dotenv

load_dotenv()

class LLMConfig:
    """Конфигурация для работы с локальной LLM"""
    
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'gemma3:4b')
    OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', 120))
    
    # Промпты для обработки имен
    GENDER_DETERMINATION_PROMPT = """Ты - эксперт по русским именам. Определи пол человека по имени.

Имя: {name}

Ответь только одним словом: "male", "female" или "unknown".
Если имя неоднозначно, ответь "unknown"."""
    
    NAME_CORRECTION_PROMPT = """Ты - эксперт по русским именам. Исправь опечатки в имени, если они есть.

Исходное имя: {name}

Правила:
1. Исправляй только очевидные опечатки
2. Сохраняй оригинальное написание, если имя корректно
3. Возвращай только исправленное имя

Ответь только исправленным именем, без дополнительных комментариев."""
