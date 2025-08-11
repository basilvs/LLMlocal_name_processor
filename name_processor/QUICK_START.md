# Быстрый старт - Name Processor

## Предварительные требования

1. **Docker Desktop** - установлен и запущен
2. **Ollama** - установлен и запущен с моделью gemma3:4b

## Установка Ollama

### Windows
```bash
# Скачайте и установите с https://ollama.ai
# Или используйте winget:
winget install Ollama.Ollama
```

### Linux/macOS
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

## Настройка Ollama

```bash
# Загрузка модели
ollama pull gemma3:4b

# Запуск Ollama
ollama serve
```

## Запуск приложения

### Вариант 1: Автоматический запуск (Windows)
```bash
# Дважды кликните на файл start.bat
# Или выполните в командной строке:
start.bat
```

### Вариант 2: Ручной запуск
```bash
# Переход в папку проекта
cd name_processor

# Запуск в режиме разработки
docker-compose up --build

# Или в фоновом режиме
docker-compose up --build -d
```

## Проверка работы

1. **Веб-интерфейс**: http://localhost
2. **API**: http://localhost:5000
3. **Health check**: http://localhost:5000/health

## Тестирование

```bash
# Запуск тестов
python test_api.py
```

## Остановка

```bash
# Остановка контейнеров
docker-compose down

# Остановка с удалением данных
docker-compose down -v
```

## Устранение проблем

### Ollama недоступен
```bash
# Проверка статуса
curl http://localhost:11434/api/tags

# Перезапуск
ollama serve
```

### Порт занят
```bash
# Проверка занятых портов
netstat -an | findstr :5000
netstat -an | findstr :80

# Остановка процессов
docker-compose down
```

### Проблемы с Docker
```bash
# Пересборка образов
docker-compose down
docker-compose up --build --force-recreate
```

## Логи

```bash
# Просмотр логов
docker-compose logs backend
docker-compose logs frontend

# Логи в реальном времени
docker-compose logs -f
```
