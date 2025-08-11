# Name Processor - Локальный обработчик имен

Веб-приложение для обработки клиентских имен с использованием локально развернутой LLM (Ollama). Приложение определяет пол человека, исправляет опечатки в именах и возвращает очищенные данные через JSON API.

## Возможности

- ✅ Определение пола по имени
- ✅ Исправление опечаток в именах
- ✅ Нормализация имен
- ✅ Валидация входных данных
- ✅ Кэширование результатов (Redis)
- ✅ Пакетная обработка имен
- ✅ REST API
- ✅ Веб-интерфейс
- ✅ Мониторинг и метрики (Prometheus)
- ✅ Логирование (структурированные JSON логи)
- ✅ Rate limiting
- ✅ Контейнеризация (Docker)

## Архитектура

```
name_processor/
├── backend/                 # Python Flask API
│   ├── app.py              # Основное приложение
│   ├── services/           # Бизнес-логика
│   ├── models/             # Модели данных
│   ├── utils/              # Утилиты
│   └── config/             # Конфигурация
├── frontend/               # Веб-интерфейс
│   ├── index.html          # Главная страница
│   ├── styles.css          # Стили
│   └── script.js           # JavaScript логика
├── docker-compose.yml      # Разработка
├── docker-compose.prod.yml # Продакшн
└── README.md               # Документация
```

## Требования

- Docker и Docker Compose
- Ollama с моделью gemma3:4b (или другой)
- Минимум 4GB RAM для работы с LLM

## Быстрый старт

### 1. Установка Ollama

```bash
# Установка Ollama (https://ollama.ai)
curl -fsSL https://ollama.ai/install.sh | sh

# Загрузка модели
ollama pull gemma3:4b

# Запуск Ollama
ollama serve
```

### 2. Запуск приложения

```bash
# Клонирование репозитория
git clone <repository-url>
cd name_processor

# Запуск в режиме разработки
docker-compose up --build

# Или в продакшн режиме
docker-compose -f docker-compose.prod.yml up --build -d
```

### 3. Доступ к приложению

- **Веб-интерфейс**: http://localhost
- **API**: http://localhost:5000
- **Health check**: http://localhost:5000/health
- **Метрики**: http://localhost:5000/metrics

## API Endpoints

### POST /api/process-name
Обработка одного имени

**Запрос:**
```json
{
    "name": "Александр",
    "language": "ru"
}
```

**Ответ:**
```json
{
    "status": "success",
    "original_name": "Александр",
    "processed_name": "Александр",
    "gender": "male",
    "confidence": 0.95,
    "corrections": [],
    "language": "ru",
    "processing_time_ms": 150.5
}
```

### POST /api/batch-process
Пакетная обработка имен

**Запрос:**
```json
{
    "names": ["Александр", "Мария", "Дмитрий"],
    "language": "ru"
}
```

### GET /api/statistics
Получение статистики обработки

### GET /health
Проверка состояния сервиса

### GET /metrics
Prometheus метрики

## Примеры использования

### cURL

```bash
# Обработка одного имени
curl -X POST http://localhost:5000/api/process-name \
  -H "Content-Type: application/json" \
  -d '{"name": "Алксандр", "language": "ru"}'

# Пакетная обработка
curl -X POST http://localhost:5000/api/batch-process \
  -H "Content-Type: application/json" \
  -d '{"names": ["Александр", "Мария"], "language": "ru"}'

# Проверка здоровья
curl http://localhost:5000/health
```

### JavaScript

```javascript
// Обработка имени
const response = await fetch('http://localhost:5000/api/process-name', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        name: 'Александр',
        language: 'ru'
    })
});

const result = await response.json();
console.log(result);
```

## Конфигурация

### Переменные окружения

Создайте файл `.env` в папке `backend/`:

```env
# LLM Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
OLLAMA_TIMEOUT=30

# Application
FLASK_ENV=development
FLASK_DEBUG=true
PORT=5000

# Redis
REDIS_URL=redis://redis:6379

# Logging
LOG_LEVEL=INFO
```

### Настройка модели

Для использования другой модели Ollama:

1. Загрузите модель: `ollama pull <model-name>`
2. Измените переменную `OLLAMA_MODEL` в `.env`
3. Перезапустите контейнеры

## Разработка

### Локальная разработка

```bash
# Установка зависимостей
cd backend
pip install -r requirements.txt

# Запуск backend
python app.py

# В другом терминале - запуск frontend
cd frontend
python -m http.server 8000
```

### Тестирование

```bash
# Тест API
curl -X POST http://localhost:5000/api/process-name \
  -H "Content-Type: application/json" \
  -d '{"name": "Александр"}'

# Тест Ollama
curl http://localhost:11434/api/generate -d '{
  "model": "gemma3:4b",
  "prompt": "Определи пол по имени: Александр"
}'
```

## Мониторинг

### Логи

Логи сохраняются в папке `logs/` в формате JSON:

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "service": "name-processor",
  "operation": "process_name",
  "input": "Алксандр",
  "output": {
    "processed_name": "Александр",
    "gender": "male",
    "corrections": ["Алксандр -> Александр"]
  },
  "processing_time_ms": 150
}
```

### Метрики Prometheus

Доступны по адресу `/metrics`:

- `name_processor_requests_total` - общее количество запросов
- `name_processor_request_duration_seconds` - время обработки запросов

### Redis кэш

Статистика кэша доступна через API `/api/statistics`.

## Производительность

- **Время обработки**: ~100-500ms на имя
- **Пакетная обработка**: до 100 имен за запрос
- **Rate limiting**: 10 запросов/минуту на один endpoint
- **Кэширование**: TTL 1 час для результатов

## Безопасность

- Валидация входных данных
- Rate limiting
- CORS настройки
- Безопасные заголовки HTTP
- Изоляция контейнеров

## Устранение неполадок

### Ollama недоступен

```bash
# Проверка статуса Ollama
curl http://localhost:11434/api/tags

# Перезапуск Ollama
ollama serve
```

### Redis недоступен

```bash
# Проверка Redis
docker exec -it name_processor_redis_1 redis-cli ping

# Перезапуск Redis
docker-compose restart redis
```

### Проблемы с контейнерами

```bash
# Просмотр логов
docker-compose logs backend
docker-compose logs frontend

# Пересборка контейнеров
docker-compose down
docker-compose up --build
```

## Лицензия

MIT License

## Поддержка

Для вопросов и предложений создайте issue в репозитории проекта.
