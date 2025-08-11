import re

class NameValidator:
    """Валидатор для проверки корректности имен"""
    
    def __init__(self):
        # Регулярное выражение для русских имен
        self.russian_name_pattern = re.compile(r'^[А-Яа-яЁё\s\-]+$')
        
        # Минимальная и максимальная длина имени
        self.min_length = 2
        self.max_length = 50
        
        # Список запрещенных символов
        self.forbidden_chars = ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')', 
                               '_', '+', '=', '[', ']', '{', '}', '|', '\\', ':', 
                               ';', '"', "'", '<', '>', ',', '.', '?', '/', '0', '1', 
                               '2', '3', '4', '5', '6', '7', '8', '9']

    def is_valid_name(self, name: str) -> bool:
        """Проверка корректности имени"""
        if not name or not isinstance(name, str):
            return False
        
        # Удаление лишних пробелов
        name = name.strip()
        
        # Проверка длины
        if len(name) < self.min_length or len(name) > self.max_length:
            return False
        
        # Проверка на пустую строку после удаления пробелов
        if not name:
            return False
        
        # Проверка на запрещенные символы
        if any(char in self.forbidden_chars for char in name):
            return False
        
        # Проверка на русские символы
        if not self.russian_name_pattern.match(name):
            return False
        
        # Проверка на множественные пробелы
        if '  ' in name:
            return False
        
        return True

    def normalize_name(self, name: str) -> str:
        """Нормализация имени"""
        if not name:
            return ""
        
        # Приведение к строке
        name = str(name)
        
        # Удаление лишних пробелов
        name = name.strip()
        
        # Замена множественных пробелов на один
        name = re.sub(r'\s+', ' ', name)
        
        # Приведение к правильному регистру (первая буква заглавная, остальные строчные)
        name = name.lower().title()
        
        return name

    def validate_batch_names(self, names: list) -> dict:
        """Валидация списка имен"""
        results = {
            'valid': [],
            'invalid': [],
            'total': len(names)
        }
        
        for name in names:
            if self.is_valid_name(name):
                results['valid'].append(name)
            else:
                results['invalid'].append(name)
        
        return results

    def get_validation_errors(self, name: str) -> list:
        """Получение списка ошибок валидации для имени"""
        errors = []
        
        if not name or not isinstance(name, str):
            errors.append("Имя должно быть непустой строкой")
            return errors
        
        name = name.strip()
        
        if len(name) < self.min_length:
            errors.append(f"Имя должно содержать минимум {self.min_length} символа")
        
        if len(name) > self.max_length:
            errors.append(f"Имя не должно превышать {self.max_length} символов")
        
        if not name:
            errors.append("Имя не может быть пустым")
        
        forbidden_found = [char for char in self.forbidden_chars if char in name]
        if forbidden_found:
            errors.append(f"Имя содержит запрещенные символы: {', '.join(forbidden_found)}")
        
        if not self.russian_name_pattern.match(name):
            errors.append("Имя должно содержать только русские буквы, пробелы и дефисы")
        
        if '  ' in name:
            errors.append("Имя содержит множественные пробелы")
        
        return errors
