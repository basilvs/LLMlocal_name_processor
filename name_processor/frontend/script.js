const API_BASE_URL = 'http://localhost:5000';

// Функция для обработки одного имени
async function processName() {
    const nameInput = document.getElementById('nameInput');
    const processBtn = document.getElementById('processBtn');
    const loading = document.getElementById('loading');
    const name = nameInput.value.trim();
    
    if (!name) {
        alert('Пожалуйста, введите имя');
        return;
    }
    
    // Показываем индикатор загрузки
    processBtn.disabled = true;
    loading.style.display = 'flex';
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/process-name`, {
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
        displayResult(result);
        
    } catch (error) {
        console.error('Ошибка:', error);
        displayError('Произошла ошибка при обработке имени. Проверьте, что сервер запущен.');
    } finally {
        // Скрываем индикатор загрузки
        processBtn.disabled = false;
        loading.style.display = 'none';
    }
}

// Функция для пакетной обработки имен
async function batchProcess() {
    const batchInput = document.getElementById('batchInput');
    const batchBtn = document.getElementById('batchBtn');
    const names = batchInput.value.trim();
    
    if (!names) {
        alert('Пожалуйста, введите имена для обработки');
        return;
    }
    
    // Разбиваем текст на имена
    const nameList = names.split('\n')
        .map(name => name.trim())
        .filter(name => name.length > 0);
    
    if (nameList.length === 0) {
        alert('Не найдено имен для обработки');
        return;
    }
    
    if (nameList.length > 100) {
        alert('Максимальное количество имен: 100');
        return;
    }
    
    // Показываем индикатор загрузки
    batchBtn.disabled = true;
    batchBtn.textContent = 'Обработка...';
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/batch-process`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                names: nameList,
                language: 'ru'
            })
        });
        
        const result = await response.json();
        displayBatchResult(result);
        
    } catch (error) {
        console.error('Ошибка:', error);
        displayError('Произошла ошибка при пакетной обработке. Проверьте, что сервер запущен.');
    } finally {
        // Восстанавливаем кнопку
        batchBtn.disabled = false;
        batchBtn.textContent = 'Обработать пакет';
    }
}

// Функция для отображения результата обработки одного имени
function displayResult(result) {
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');
    
    if (result.status === 'success') {
        resultContent.innerHTML = `
            <div class="result-item">
                <strong>Исходное имя:</strong>
                <span>${result.original_name}</span>
            </div>
            <div class="result-item">
                <strong>Обработанное имя:</strong>
                <span>${result.processed_name}</span>
            </div>
            <div class="result-item">
                <strong>Пол:</strong>
                <span>${getGenderText(result.gender)}</span>
            </div>
            <div class="result-item">
                <strong>Уверенность:</strong>
                <span>${(result.confidence * 100).toFixed(1)}%</span>
            </div>
            ${result.corrections.length > 0 ? `
                <div class="result-item">
                    <strong>Исправления:</strong>
                    <span>${result.corrections.join(', ')}</span>
                </div>
            ` : ''}
            <div class="result-item">
                <strong>Время обработки:</strong>
                <span>${result.processing_time_ms} мс</span>
            </div>
        `;
    } else {
        resultContent.innerHTML = `
            <div class="error">
                <strong>Ошибка:</strong> ${result.error}
                ${result.validation_errors ? `
                    <br><br><strong>Детали ошибок:</strong>
                    <ul>
                        ${result.validation_errors.map(error => `<li>${error}</li>`).join('')}
                    </ul>
                ` : ''}
            </div>
        `;
    }
    
    resultSection.style.display = 'block';
}

// Функция для отображения результатов пакетной обработки
function displayBatchResult(result) {
    const batchResults = document.getElementById('batchResults');
    const batchContent = document.getElementById('batchContent');
    
    if (result.status === 'success') {
        let html = `<p><strong>Обработано имен:</strong> ${result.total_processed}</p>`;
        
        result.results.forEach((item, index) => {
            if (item.status === 'success') {
                html += `
                    <div class="batch-item">
                        <div class="batch-item-header">
                            <span class="batch-item-name">${item.original_name} → ${item.processed_name}</span>
                            <span class="batch-item-gender gender-${item.gender}">${getGenderText(item.gender)}</span>
                        </div>
                        <div>Уверенность: ${(item.confidence * 100).toFixed(1)}% | Время: ${item.processing_time_ms} мс</div>
                        ${item.corrections.length > 0 ? `<div>Исправления: ${item.corrections.join(', ')}</div>` : ''}
                    </div>
                `;
            } else {
                html += `
                    <div class="batch-item">
                        <div class="batch-item-header">
                            <span class="batch-item-name">${item.original_name}</span>
                            <span class="batch-item-gender gender-unknown">Ошибка</span>
                        </div>
                        <div class="error">${item.error}</div>
                    </div>
                `;
            }
        });
        
        batchContent.innerHTML = html;
    } else {
        batchContent.innerHTML = `
            <div class="error">
                <strong>Ошибка:</strong> ${result.error}
                ${result.invalid_names ? `
                    <br><br><strong>Некорректные имена:</strong>
                    <ul>
                        ${result.invalid_names.map(name => `<li>${name}</li>`).join('')}
                    </ul>
                ` : ''}
            </div>
        `;
    }
    
    batchResults.style.display = 'block';
}

// Функция для отображения ошибок
function displayError(message) {
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');
    
    resultContent.innerHTML = `<div class="error">${message}</div>`;
    resultSection.style.display = 'block';
}

// Функция для получения текстового представления пола
function getGenderText(gender) {
    const genderMap = {
        'male': 'Мужской',
        'female': 'Женский',
        'unknown': 'Неопределен'
    };
    return genderMap[gender] || gender;
}

// Функция для тестирования с примером имени
function testName(name) {
    document.getElementById('nameInput').value = name;
    processName();
}

// Функция для проверки состояния сервера
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const result = await response.json();
        
        if (result.status === 'healthy') {
            console.log('Сервер работает нормально');
            if (!result.ollama_available) {
                console.warn('Ollama недоступен');
            }
        } else {
            console.error('Сервер не работает:', result.error);
        }
    } catch (error) {
        console.error('Не удалось проверить состояние сервера:', error);
    }
}

// Функция для получения статистики
async function getStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/statistics`);
        const stats = await response.json();
        console.log('Статистика:', stats);
    } catch (error) {
        console.error('Ошибка получения статистики:', error);
    }
}

// Обработчики событий
document.addEventListener('DOMContentLoaded', function() {
    // Проверяем состояние сервера при загрузке страницы
    checkServerHealth();
    
    // Добавляем обработчик Enter для поля ввода имени
    document.getElementById('nameInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            processName();
        }
    });
    
    // Добавляем обработчик Enter для поля пакетной обработки
    document.getElementById('batchInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && e.ctrlKey) {
            batchProcess();
        }
    });
});

// Экспорт функций для использования в консоли браузера
window.processName = processName;
window.batchProcess = batchProcess;
window.testName = testName;
window.checkServerHealth = checkServerHealth;
window.getStatistics = getStatistics;
