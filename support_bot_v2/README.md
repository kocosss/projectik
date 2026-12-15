# Чат-бот поддержки учебного портала (Итоговый проект)

Веб-приложение с чат-ботом технической поддержки студентов.
Реализовано на **FastAPI** (Python) и нативном **HTML/CSS/JS** (ES6-модули).

## Структура проекта

```text
support_bot_v2/
├── backend/
│   ├── alembic/              # Миграции базы данных
│   ├── app/
│   │   ├── models/           # SQLAlchemy-модели (User, Session, Message)
│   │   ├── routers/          # Эндпоинты (auth.py, chat.py)
│   │   ├── schemas/          # Pydantic-схемы валидации
│   │   ├── services/         # Логика ответов бота
│   │   ├── auth.py           # Хэширование паролей и JWT
│   │   ├── database.py       # Подключение к БД
│   │   └── main.py           # Точка входа FastAPI и логирование
│   ├── tests/                # Автотесты (pytest)
│   ├── alembic.ini
│   └── requirements.txt
└── frontend/
    ├── css/style.css         # Стили, CSS-переменные, адаптив
    ├── js/
    │   ├── api.js            # Работа с fetch и localStorage
    │   ├── ui.js             # Отрисовка сообщений и индикатор печати
    │   └── main.js           # Основная логика и обработчики событий
    └── index.html
```

## Установка и запуск

### 1. Запуск Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows (для Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
```

Применяем миграции Alembic для создания таблиц в SQLite:

```bash
alembic upgrade head
```

Запускаем сервер:

```bash
uvicorn app.main:app --reload
```

Документация API (Swagger UI) будет доступна по адресу: `http://127.0.0.1:8000/docs`

### 2. Запуск Frontend

Откройте папку `frontend` через **Live Server** в VS Code или запустите простой сервер Python в новом терминале:

```bash
cd frontend
python -m http.server 5500
```

Откройте в браузере: `http://127.0.0.1:5500`

### 3. Запуск тестов

Из папки `backend`:

```bash
pytest
```

## Примеры запросов к API

- **Регистрация:** `POST /auth/register` — `{"username": "ivan", "password": "password123"}`
- **Вход:** `POST /auth/login` — `{"username": "ivan", "password": "password123"}`
- **Новая сессия:** `POST /chat/session` (с заголовком `Authorization: Bearer <token>`)
- **Отправка сообщения:** `POST /chat/message` — `{"session_id": 1, "text": "Как подключить Wi-Fi?"}`
- **История диалога:** `GET /chat/history/1`
