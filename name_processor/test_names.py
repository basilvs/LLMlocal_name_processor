#!/usr/bin/env python3
import requests
import json

def test_name(name):
    """Тест обработки одного имени"""
    url = "http://localhost:5000/api/process-name"
    data = {
        "name": name,
        "language": "ru"
    }
    
    try:
        print(f"\nТестирование имени: {name}")
        response = requests.post(url, json=data, timeout=180)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("status") == "success":
                print(f"✅ Успех: {result['original_name']} → {result['processed_name']} ({result['gender']})")
                print(f"   Время: {result['processing_time_ms']:.1f}ms")
                if result['corrections']:
                    print(f"   Исправления: {', '.join(result['corrections'])}")
            else:
                print(f"❌ Ошибка: {result.get('error', 'Неизвестная ошибка')}")
        else:
            print(f"❌ HTTP ошибка: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Исключение: {e}")

def main():
    """Тестирование различных имен"""
    names = [
        "Александр",
        "Александра", 
        "Алксандр",  # с опечаткой
        "Мария",
        "Маря",      # с опечаткой
        "Дмитрий",
        "Екатерина"
    ]
    
    print("🚀 Тестирование обработки имен")
    print("=" * 50)
    
    for name in names:
        test_name(name)
    
    print("\n" + "=" * 50)
    print("✅ Тестирование завершено!")

if __name__ == "__main__":
    main()
