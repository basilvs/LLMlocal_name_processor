#!/usr/bin/env python3
import requests
import json

def test_process_name():
    """Простой тест обработки имени"""
    url = "http://localhost:5000/api/process-name"
    data = {
        "name": "Александр",
        "language": "ru"
    }
    
    try:
        print("Отправка запроса...")
        response = requests.post(url, json=data, timeout=180)  # 3 минуты таймаут
        print(f"Статус: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("Результат:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Ошибка: {response.text}")
            
    except requests.exceptions.Timeout:
        print("Таймаут запроса")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    test_process_name()
