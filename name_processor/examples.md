# Примеры использования Name Processor API

## Примеры запросов к Ollama

### Генерация ответа
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "gemma3:4b",
  "prompt": "Определи пол по имени: Александр"
}'
```

### Чат с моделью
```bash
curl http://localhost:11434/api/chat -d '{
  "model": "gemma3:4b",
  "messages": [
    { "role": "user", "content": "Исправь опечатку в имени: Алксандр" }
  ]
}'
```

## Примеры API запросов

### 1. Обработка одного имени

```bash
curl -X POST http://localhost:5000/api/process-name \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Александр",
    "language": "ru"
  }'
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

### 2. Обработка имени с опечаткой

```bash
curl -X POST http://localhost:5000/api/process-name \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Алксандр",
    "language": "ru"
  }'
```

**Ответ:**
```json
{
  "status": "success",
  "original_name": "Алксандр",
  "processed_name": "Александр",
  "gender": "male",
  "confidence": 0.85,
  "corrections": ["Алксандр -> Александр"],
  "language": "ru",
  "processing_time_ms": 200.3
}
```

### 3. Пакетная обработка имен

```bash
curl -X POST http://localhost:5000/api/batch-process \
  -H "Content-Type: application/json" \
  -d '{
    "names": ["Александр", "Мария", "Дмитрий", "Екатерина"],
    "language": "ru"
  }'
```

**Ответ:**
```json
{
  "status": "success",
  "results": [
    {
      "status": "success",
      "original_name": "Александр",
      "processed_name": "Александр",
      "gender": "male",
      "confidence": 0.95,
      "corrections": [],
      "language": "ru",
      "processing_time_ms": 150.5
    },
    {
      "status": "success",
      "original_name": "Мария",
      "processed_name": "Мария",
      "gender": "female",
      "confidence": 0.95,
      "corrections": [],
      "language": "ru",
      "processing_time_ms": 120.2
    }
  ],
  "total_processed": 4
}
```

### 4. Получение статистики

```bash
curl http://localhost:5000/api/statistics
```

**Ответ:**
```json
{
  "cache_size": 15,
  "ollama_health": true
}
```

### 5. Проверка состояния сервиса

```bash
curl http://localhost:5000/health
```

**Ответ:**
```json
{
  "status": "healthy",
  "ollama_available": true,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## JavaScript примеры

### Обработка имени
```javascript
async function processName(name) {
    try {
        const response = await fetch('http://localhost:5000/api/process-name', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name: name,
                language: 'ru'
            })
        });
        
        const result = await response.json();
        console.log('Результат:', result);
        
        if (result.status === 'success') {
            console.log(`Имя: ${result.original_name} → ${result.processed_name}`);
            console.log(`Пол: ${result.gender}`);
            console.log(`Уверенность: ${(result.confidence * 100).toFixed(1)}%`);
        } else {
            console.error('Ошибка:', result.error);
        }
    } catch (error) {
        console.error('Ошибка запроса:', error);
    }
}

// Использование
processName('Александр');
```

### Пакетная обработка
```javascript
async function batchProcess(names) {
    try {
        const response = await fetch('http://localhost:5000/api/batch-process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                names: names,
                language: 'ru'
            })
        });
        
        const result = await response.json();
        
        if (result.status === 'success') {
            result.results.forEach((item, index) => {
                console.log(`${index + 1}. ${item.original_name} → ${item.processed_name} (${item.gender})`);
            });
        }
    } catch (error) {
        console.error('Ошибка:', error);
    }
}

// Использование
batchProcess(['Александр', 'Мария', 'Дмитрий']);
```

## Python примеры

### Обработка имени
```python
import requests
import json

def process_name(name):
    try:
        response = requests.post(
            'http://localhost:5000/api/process-name',
            json={
                'name': name,
                'language': 'ru'
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"Имя: {result['original_name']} → {result['processed_name']}")
            print(f"Пол: {result['gender']}")
            print(f"Уверенность: {result['confidence']:.1%}")
            return result
        else:
            print(f"Ошибка: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Ошибка запроса: {e}")
        return None

# Использование
result = process_name('Александр')
```

### Пакетная обработка
```python
def batch_process(names):
    try:
        response = requests.post(
            'http://localhost:5000/api/batch-process',
            json={
                'names': names,
                'language': 'ru'
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            for i, item in enumerate(result['results']):
                print(f"{i+1}. {item['original_name']} → {item['processed_name']} ({item['gender']})")
            return result
        else:
            print(f"Ошибка: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Ошибка запроса: {e}")
        return None

# Использование
names = ['Александр', 'Мария', 'Дмитрий', 'Екатерина']
results = batch_process(names)
```

## Тестовые случаи

### Мужские имена
- Александр → male
- Дмитрий → male
- Сергей → male
- Владимир → male
- Андрей → male

### Женские имена
- Мария → female
- Екатерина → female
- Анна → female
- Ольга → female
- Наталья → female

### Имена с опечатками
- Алксандр → Александр
- Маря → Мария
- Дмитри → Дмитрий
- Екатерин → Екатерина

### Неоднозначные имена
- Алекс → unknown (может быть мужским или женским)
- Саша → unknown (сокращение от Александр/Александра)
