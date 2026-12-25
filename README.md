# my-fastapi-project

Содержит два микросервиса на базе FastAPI с хранением данных в SQLite, упакованные в Docker-контейнеры.

## Структура проекта

- `todo_app` — сервис управления задачами (ToDo).
- `shorturl_app` — сервис сокращения URL.
- `Dockerfile` — инструкции для сборки образов.
- `requirements.txt` — зависимости Python.

## Особенности сервисов

Документация Swagger (OpenAPI) доступна по адресу `/docs` для каждого сервиса.

### ToDo-сервис

- `POST /items` — создание новой задачи.
- `GET /items` — получение списка всех задач.
- `GET /items/{item_id}` — получение задачи по её уникальному идентификатору.
- `PUT /items/{item_id}` — обновление данных задачи.
- `DELETE /items/{item_id}` — удаление задачи из базы данных.

### Short URL-сервис

- `POST /shorten` — принимает JSON `{"url": "..."}` и возвращает короткую ссылку.
- `GET /{short_id}` — перенаправляет на полный URL.
- `GET /stats/{short_id}` — возвращает JSON с информацией о ссылке.

## Локальный запуск (без Docker)

```bash
cd todo_app
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000

cd ../shorturl_app
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```

## Запуск через Docker

1. Создание именованных томов для файлов баз данных SQLite:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

2. Запуск контейнеров:

```bash
docker run -d -p 8000:80 -v todo_data:/app/data ksenniia/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data ksenniia/shorturl-service:latest
```

Документация после запуска: http://localhost:8000/docs и http://localhost:8001/docs

## Сборка и публикация образов

```bash
docker login
docker build -t ksenniia/todo-service:latest todo_app/
docker build -t ksenniia/shorturl-service:latest shorturl_app/
docker push ksenniia/todo-service:latest
docker push ksenniia/shorturl-service:latest
```

## Ссылки

- GitHub-репозиторий: https://github.com/davutcu/my-fastapi-project
- Docker Hub:
  - https://hub.docker.com/r/ksenniia/todo-service
  - https://hub.docker.com/r/ksenniia/shorturl-service
