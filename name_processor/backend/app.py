import os
import structlog
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from services.name_processor import NameProcessor
from models.name_model import NameProcessingRequest, BatchProcessingRequest
from utils.validators import NameValidator

# Настройка логирования
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Создание Flask приложения
app = Flask(__name__)
CORS(app)

# Настройка rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Инициализация сервисов
name_processor = NameProcessor()
validator = NameValidator()

# Prometheus метрики
REQUEST_COUNT = Counter('name_processor_requests_total', 'Total requests', ['endpoint', 'status'])
REQUEST_DURATION = Histogram('name_processor_request_duration_seconds', 'Request duration', ['endpoint'])

@app.route('/api/process-name', methods=['POST'])
@limiter.limit("10 per minute")
def process_name():
    """API endpoint для обработки одного имени"""
    import time
    start_time = time.time()
    
    try:
        data = request.get_json()
        if not data:
            REQUEST_COUNT.labels(endpoint='/api/process-name', status='error').inc()
            return jsonify({
                'error': 'Отсутствуют данные в запросе',
                'status': 'error'
            }), 400
        
        name = data.get('name', '').strip()
        language = data.get('language', 'ru')
        
        if not name:
            REQUEST_COUNT.labels(endpoint='/api/process-name', status='error').inc()
            return jsonify({
                'error': 'Имя не может быть пустым',
                'status': 'error'
            }), 400
        
        # Валидация имени
        if not validator.is_valid_name(name):
            errors = validator.get_validation_errors(name)
            REQUEST_COUNT.labels(endpoint='/api/process-name', status='error').inc()
            return jsonify({
                'error': 'Некорректное имя',
                'validation_errors': errors,
                'status': 'error'
            }), 400
        
        # Обработка имени
        result = name_processor.process_name(name, language)
        
        # Логирование результата
        if result['status'] == 'success':
            logger.info("Имя обработано успешно", 
                       name=name, 
                       gender=result['gender'],
                       confidence=result['confidence'])
            REQUEST_COUNT.labels(endpoint='/api/process-name', status='success').inc()
        else:
            logger.error("Ошибка обработки имени", 
                        name=name, 
                        error=result.get('error'))
            REQUEST_COUNT.labels(endpoint='/api/process-name', status='error').inc()
        
        return jsonify(result)
        
    except Exception as e:
        logger.error("Неожиданная ошибка при обработке имени", 
                    error=str(e), 
                    name=data.get('name') if data else None)
        REQUEST_COUNT.labels(endpoint='/api/process-name', status='error').inc()
        return jsonify({
            'error': 'Внутренняя ошибка сервера',
            'status': 'error'
        }), 500
    finally:
        REQUEST_DURATION.labels(endpoint='/api/process-name').observe(time.time() - start_time)

@app.route('/api/batch-process', methods=['POST'])
@limiter.limit("5 per minute")
def batch_process_names():
    """API endpoint для пакетной обработки имен"""
    import time
    start_time = time.time()
    
    try:
        data = request.get_json()
        if not data:
            REQUEST_COUNT.labels(endpoint='/api/batch-process', status='error').inc()
            return jsonify({
                'error': 'Отсутствуют данные в запросе',
                'status': 'error'
            }), 400
        
        names = data.get('names', [])
        language = data.get('language', 'ru')
        
        if not names or not isinstance(names, list):
            REQUEST_COUNT.labels(endpoint='/api/batch-process', status='error').inc()
            return jsonify({
                'error': 'Список имен не может быть пустым',
                'status': 'error'
            }), 400
        
        if len(names) > 100:  # Ограничение на количество имен
            REQUEST_COUNT.labels(endpoint='/api/batch-process', status='error').inc()
            return jsonify({
                'error': 'Максимальное количество имен: 100',
                'status': 'error'
            }), 400
        
        # Валидация имен
        validation_result = validator.validate_batch_names(names)
        if validation_result['invalid']:
            REQUEST_COUNT.labels(endpoint='/api/batch-process', status='error').inc()
            return jsonify({
                'error': 'Некоторые имена некорректны',
                'invalid_names': validation_result['invalid'],
                'status': 'error'
            }), 400
        
        # Обработка имен
        results = name_processor.batch_process_names(validation_result['valid'], language)
        
        logger.info("Пакетная обработка завершена", 
                   total_names=len(names),
                   successful=len([r for r in results if r['status'] == 'success']))
        
        REQUEST_COUNT.labels(endpoint='/api/batch-process', status='success').inc()
        return jsonify({
            'status': 'success',
            'results': results,
            'total_processed': len(results)
        })
        
    except Exception as e:
        logger.error("Неожиданная ошибка при пакетной обработке", error=str(e))
        REQUEST_COUNT.labels(endpoint='/api/batch-process', status='error').inc()
        return jsonify({
            'error': 'Внутренняя ошибка сервера',
            'status': 'error'
        }), 500
    finally:
        REQUEST_DURATION.labels(endpoint='/api/batch-process').observe(time.time() - start_time)

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """API endpoint для получения статистики"""
    try:
        stats = name_processor.get_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error("Ошибка получения статистики", error=str(e))
        return jsonify({
            'error': 'Ошибка получения статистики',
            'status': 'error'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        ollama_health = name_processor.ollama_service.health_check()
        return jsonify({
            'status': 'healthy',
            'ollama_available': ollama_health,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@app.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus metrics endpoint"""
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

@app.route('/', methods=['GET'])
def index():
    """Корневой endpoint с информацией об API"""
    return jsonify({
        'service': 'Name Processor API',
        'version': '1.0.0',
        'endpoints': {
            'process_name': '/api/process-name (POST)',
            'batch_process': '/api/batch-process (POST)',
            'statistics': '/api/statistics (GET)',
            'health': '/health (GET)',
            'metrics': '/metrics (GET)'
        },
        'description': 'API для обработки клиентских имен с использованием локальной LLM'
    })

if __name__ == '__main__':
    import time
    from datetime import datetime
    
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    
    logger.info("Запуск Name Processor API", port=port, debug=debug)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
