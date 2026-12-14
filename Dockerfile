# Официальный облегчённый образ Python.
FROM python:3.12-slim

# Не создавать файлы .pyc и сразу выводить журналы приложения в Docker.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Все следующие команды выполняются внутри каталога /app.
WORKDIR /app

# Сначала копируем только зависимости — так Docker сможет кэшировать их установку.
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Копируем исходный код (включая docker-entrypoint.sh и демо-fixture).
COPY . .
RUN mkdir -p /app/data

# Приложение внутри контейнера принимает запросы на порту 8000.
EXPOSE 8000

# При старте контейнера скрипт применит миграции, соберёт статические файлы,
# при первом запуске загрузит демо-данные и затем запустит Gunicorn.
# Запуск через sh не зависит от права на выполнение файла (важно для ZIP из Windows).
ENTRYPOINT ["sh", "/app/docker-entrypoint.sh"]
