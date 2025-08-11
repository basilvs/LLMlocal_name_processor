#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы Name Processor API
"""

import requests
import json
import time

API_BASE_URL = "http://localhost:5000"

def test_health():
    """Тест health check endpoint"""
    print("🔍 Тестирование health check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check: {data}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_process_name(name):
    """Тест обработки одного имени"""
    print(f"🔍 Тестирование обработки имени: {name}")
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/process-name",
            json={"name": name, "language": "ru"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Результат: {json.dumps(data, ensure_ascii=False, indent=2)}")
            return True
        else:
            print(f"❌ Ошибка: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка запроса: {e}")
        return False

def test_batch_process(names):
    """Тест пакетной обработки имен"""
    print(f"🔍 Тестирование пакетной обработки: {names}")
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/batch-process",
            json={"names": names, "language": "ru"},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Результат пакетной обработки:")
            for i, result in enumerate(data.get('results', [])):
                print(f"  {i+1}. {result.get('original_name', 'N/A')} → {result.get('processed_name', 'N/A')} ({result.get('gender', 'N/A')})")
            return True
        else:
            print(f"❌ Ошибка: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка запроса: {e}")
        return False

def test_statistics():
    """Тест получения статистики"""
    print("🔍 Тестирование получения статистики...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/statistics", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Статистика: {json.dumps(data, ensure_ascii=False, indent=2)}")
            return True
        else:
            print(f"❌ Ошибка: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка запроса: {e}")
        return False

def test_ollama_connection():
    """Тест подключения к Ollama"""
    print("🔍 Тестирование подключения к Ollama...")
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [model['name'] for model in data.get('models', [])]
            print(f"✅ Доступные модели Ollama: {models}")
            return True
        else:
            print(f"❌ Ollama недоступен: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ошибка подключения к Ollama: {e}")
        return False

def main():
    """Основная функция тестирования"""
    print("🚀 Запуск тестов Name Processor API")
    print("=" * 50)
    
    # Тест подключения к Ollama
    ollama_ok = test_ollama_connection()
    print()
    
    # Тест health check
    health_ok = test_health()
    print()
    
    if not health_ok:
        print("❌ API недоступен. Убедитесь, что сервер запущен.")
        return
    
    # Тест обработки отдельных имен
    test_names = [
        "Александр",
        "Александра", 
        "Алксандр",  # с опечаткой
        "Мария",
        "Маря",      # с опечаткой
        "Дмитрий",
        "Екатерина"
    ]
    
    success_count = 0
    for name in test_names:
        if test_process_name(name):
            success_count += 1
        print()
        time.sleep(1)  # Небольшая пауза между запросами
    
    # Тест пакетной обработки
    batch_names = ["Александр", "Мария", "Дмитрий", "Екатерина"]
    test_batch_process(batch_names)
    print()
    
    # Тест статистики
    test_statistics()
    print()
    
    # Итоговый отчет
    print("=" * 50)
    print(f"📊 Итоговый отчет:")
    print(f"   Ollama доступен: {'✅' if ollama_ok else '❌'}")
    print(f"   API доступен: {'✅' if health_ok else '❌'}")
    print(f"   Успешных обработок: {success_count}/{len(test_names)}")
    
    if success_count == len(test_names) and health_ok:
        print("🎉 Все тесты пройдены успешно!")
    else:
        print("⚠️  Некоторые тесты не пройдены. Проверьте настройки.")

if __name__ == "__main__":
    main()
