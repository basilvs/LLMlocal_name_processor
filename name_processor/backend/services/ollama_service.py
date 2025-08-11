import requests
import json
import logging
import structlog
from typing import Dict, Any
from config.llm_config import LLMConfig

logger = structlog.get_logger()

class OllamaService:
    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or LLMConfig.OLLAMA_BASE_URL
        self.model = model or LLMConfig.OLLAMA_MODEL
        self.timeout = LLMConfig.OLLAMA_TIMEOUT

    def generate_response(self, prompt: str) -> str:
        """Генерация ответа через Ollama API"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
            
            logger.info("Отправка запроса к Ollama", 
                       model=self.model, 
                       prompt_length=len(prompt))
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            response_text = result.get("response", "").strip()
            
            logger.info("Получен ответ от Ollama", 
                       response_length=len(response_text))
            
            return response_text
            
        except requests.exceptions.RequestException as e:
            logger.error("Ошибка запроса к Ollama", 
                        error=str(e), 
                        base_url=self.base_url)
            raise

    def chat_completion(self, messages: list) -> str:
        """Чат с моделью через Ollama API"""
        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False
            }
            
            logger.info("Отправка чат-запроса к Ollama", 
                       model=self.model, 
                       messages_count=len(messages))
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            response_text = result.get("message", {}).get("content", "").strip()
            
            logger.info("Получен чат-ответ от Ollama", 
                       response_length=len(response_text))
            
            return response_text
            
        except requests.exceptions.RequestException as e:
            logger.error("Ошибка чата с Ollama", 
                        error=str(e), 
                        base_url=self.base_url)
            raise

    def determine_gender(self, name: str) -> str:
        """Определение пола по имени"""
        prompt = LLMConfig.GENDER_DETERMINATION_PROMPT.format(name=name)
        
        logger.info("Определение пола", name=name)
        
        response = self.generate_response(prompt)
        gender = response.lower().strip()
        
        # Валидация ответа
        valid_genders = ['male', 'female', 'unknown']
        if gender not in valid_genders:
            logger.warning("Неожиданный ответ для определения пола", 
                          response=gender, 
                          name=name)
            gender = 'unknown'
        
        logger.info("Определен пол", name=name, gender=gender)
        return gender

    def correct_name(self, name: str) -> str:
        """Исправление опечаток в имени"""
        prompt = LLMConfig.NAME_CORRECTION_PROMPT.format(name=name)
        
        logger.info("Исправление имени", original_name=name)
        
        response = self.generate_response(prompt)
        corrected_name = response.strip()
        
        logger.info("Исправлено имя", 
                   original_name=name, 
                   corrected_name=corrected_name)
        
        return corrected_name

    def health_check(self) -> bool:
        """Проверка доступности Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
