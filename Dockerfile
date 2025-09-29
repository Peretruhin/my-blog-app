FROM python:3.9-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY . .

# Создание переменной окружения для Python
ENV PYTHONUNBUFFERED=1

# Запуск приложения
CMD ["python", "app.py"]