# my-fastapi-project
Содержит два микросервиса на базе FastAPI с хранением данных в SQLite и в Docker-контейнеры
## Структура проекта
todo_app — сервис управления задачами (ToDo).
shorturl_app — сервис сокращения URL.
Dockerfile — инструкции для сборки образов.
requirements.txt — зависимости Python.

## Два микросервиса на базе FastAPI с хранением данных в SQLite
todo_app — ToDo-сервис: CRUD-операции для списка задач (порт 8000).
shorturl_app — сервис сокращения URL: короткие ссылки, редирект и статистика (порт 8001).

## Особенности сервиса
### ToDo-сервис

`POST /items` — создание новой задачи
 `GET /items` — получение списка всех задач
 `GET /items/{item_id}` — получение задачи по её уникальному идентификатору
 `PUT /items/{item_id}` — обновление данных задачи
 `DELETE /items/{item_id}` — удаление задачи из базы данных

### Short URL-сервис

 `POST /shorten` — принимает JSON  и возвращает короткую ссылку
 `GET /{short_id}` — перенаправляет на полный URL
 `GET /stats/{short_id}` — возвращает JSON с информацией о ссылке



## Запуск  Docker 
1. Создание именованных томов
Выполните команды для создания томов, которые будут хранить файлы баз данных SQLite:
docker volume create todo_data
docker volume create shorturl_data
2. Запуск контейнеров
ToDo сервис: docker run -d -p 8000:80 -v todo_data:/app/data davutcu/todo-service:latest
ShortURL сервис: docker run -d -p 8001:80 -v shorturl_data:/app/data davutcu/shorturl-service:latest

## Публикация образов:
docker push davutcu/todo-service:latest
docker push davutcu/shorturl-service:latest

## Локальный запуск (без Docker)
bash
cd todo_app
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000

cd ../shorturl_app
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8001

## Ссылки
GitHub-репозиторий: https://github.com/davutcu/my-fastapi-project
Docker Hub:
  - https://hub.docker.com/r/davutcu/todo-service
  - https://hub.docker.com/r/davutcu/shorturl-service
