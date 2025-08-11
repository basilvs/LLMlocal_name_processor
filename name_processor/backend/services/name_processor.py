import time
import redis
import structlog
from typing import Dict, Any, List
from services.ollama_service import OllamaService
from utils.validators import NameValidator

logger = structlog.get_logger()

class NameProcessor:
    def __init__(self, redis_url: str = None):
        self.ollama_service = OllamaService()
        self.validator = NameValidator()
        
        # Инициализация Redis для кэширования
        try:
            self.redis_client = redis.from_url(redis_url or "redis://redis:6379")
            self.redis_client.ping()
            logger.info("Redis подключен успешно")
        except Exception as e:
            logger.warning("Redis недоступен, кэширование отключено", error=str(e))
            self.redis_client = None

    def _get_cache_key(self, name: str, operation: str) -> str:
        """Генерация ключа кэша"""
        return f"name_processor:{operation}:{name.lower().strip()}"

    def _get_from_cache(self, cache_key: str) -> Dict[str, Any]:
        """Получение данных из кэша"""
        if not self.redis_client:
            return None
        
        try:
            cached_data = self.redis_client.get(cache_key)
            if cached_data:
                import json
                return json.loads(cached_data)
        except Exception as e:
            logger.warning("Ошибка чтения из кэша", error=str(e))
        
        return None

    def _set_cache(self, cache_key: str, data: Dict[str, Any], ttl: int = 3600):
        """Сохранение данных в кэш"""
        if not self.redis_client:
            return
        
        try:
            import json
            self.redis_client.setex(cache_key, ttl, json.dumps(data))
        except Exception as e:
            logger.warning("Ошибка записи в кэш", error=str(e))

    def process_name(self, name: str, language: str = 'ru') -> Dict[str, Any]:
        """Основной метод обработки имени"""
        start_time = time.time()
        
        try:
            # Валидация входных данных
            if not self.validator.is_valid_name(name):
                return {
                    'status': 'error',
                    'error': 'Некорректное имя',
                    'original_name': name
                }

            # Проверка кэша
            cache_key = self._get_cache_key(name, 'process')
            cached_result = self._get_from_cache(cache_key)
            if cached_result:
                logger.info("Результат получен из кэша", name=name)
                return cached_result

            # Обработка имени
            original_name = name.strip()
            corrected_name = self.ollama_service.correct_name(original_name)
            gender = self.ollama_service.determine_gender(corrected_name)

            # Определение исправлений
            corrections = []
            if original_name != corrected_name:
                corrections.append(f"{original_name} -> {corrected_name}")

            # Расчет уверенности
            confidence = self._calculate_confidence(original_name, corrected_name, gender)

            # Формирование результата
            result = {
                'status': 'success',
                'original_name': original_name,
                'processed_name': corrected_name,
                'gender': gender,
                'confidence': confidence,
                'corrections': corrections,
                'language': language,
                'processing_time_ms': round((time.time() - start_time) * 1000, 2)
            }

            # Сохранение в кэш
            self._set_cache(cache_key, result)

            logger.info("Имя обработано успешно", 
                       original_name=original_name,
                       processed_name=corrected_name,
                       gender=gender,
                       confidence=confidence,
                       processing_time_ms=result['processing_time_ms'])

            return result

        except Exception as e:
            logger.error("Ошибка обработки имени", 
                        name=name, 
                        error=str(e))
            
            return {
                'status': 'error',
                'error': 'Внутренняя ошибка сервера',
                'original_name': name,
                'processing_time_ms': round((time.time() - start_time) * 1000, 2)
            }

    def _calculate_confidence(self, original_name: str, corrected_name: str, gender: str) -> float:
        """Расчет уверенности в результате"""
        confidence = 0.8  # Базовая уверенность
        
        # Увеличение уверенности если имя не изменилось
        if original_name == corrected_name:
            confidence += 0.1
        
        # Увеличение уверенности для определенного пола
        if gender in ['male', 'female']:
            confidence += 0.1
        
        # Уменьшение уверенности для неопределенного пола
        if gender == 'unknown':
            confidence -= 0.2
        
        return min(confidence, 1.0)

    def batch_process_names(self, names: List[str], language: str = 'ru') -> List[Dict[str, Any]]:
        """Пакетная обработка имен"""
        results = []
        
        for name in names:
            result = self.process_name(name, language)
            results.append(result)
        
        return results

    def get_statistics(self) -> Dict[str, Any]:
        """Получение статистики обработки"""
        if not self.redis_client:
            return {'error': 'Redis недоступен'}
        
        try:
            # Подсчет ключей в кэше
            keys = self.redis_client.keys("name_processor:*")
            cache_size = len(keys)
            
            return {
                'cache_size': cache_size,
                'ollama_health': self.ollama_service.health_check()
            }
        except Exception as e:
            logger.error("Ошибка получения статистики", error=str(e))
            return {'error': 'Ошибка получения статистики'}
