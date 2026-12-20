# api-drills

Упражнения по FastAPI с автотестами pytest — курс «Современные веб-технологии» (WEB 3210), недели 9 (REST API на FastAPI) и 12 (аутентификация и безопасность).

## Неделя 9 — `tests/test_w9_books.py`

| № | Упражнение | Где |
|---|---|---|
| 1 | `POST /books` → `201` и заголовок `Location` | `app/routers/books.py` |
| 2 | раздельные схемы Create / Update / Read, `extra="forbid"`, `422` со списком полей | `app/schemas.py`, `app/errors.py` |
| 3 | `404` в едином формате `{code, message}` | `app/errors.py` |
| 4 | `PATCH` меняет только переданные поля (`exclude_unset`) | `app/storage.py` |
| 5 | `DELETE` → `204`, повтор → `404` | `app/routers/books.py` |
| 6 | пагинация через зависимость `Depends`, ограничения `page ≥ 1`, `size ≤ 50` | `app/dependencies.py` |
| 7 | фильтры `q` и `author` в query-параметрах | `app/routers/books.py` |
| 8 | OpenAPI описывает маршруты и коды ошибок | `/openapi.json`, `/docs` |

## Неделя 12 — `tests/test_w12_security.py`

| № | Упражнение | Где |
|---|---|---|
| 9 | bcrypt: соль, проверка пароля | `app/security.py` |
| 10 | секрет только из окружения, без значения по умолчанию | `app/security.py` |
| 11 | регистрация и вход по OAuth2 password flow, access-токен на 15 минут | `app/routers/auth.py` |
| 12 | `get_current_user`: без токена, с мусором и с поддельной подписью → `401` | `app/routers/auth.py` |
| 13 | просроченный токен и refresh вместо access → `401` | `app/security.py` |
| 14 | обновление пары токенов по refresh | `/auth/refresh` |
| 15 | роли `member` / `librarian`: `403` для читателя | `require_role` |
| 16 | поиск устойчив к SQL-инъекции (параметры и экранирование `LIKE`) | `app/routers/search.py` |
| 17 | скрытые записи не попадают в выдачу | `app/routers/search.py` |
| 18 | CORS разрешает только адреса из `CORS_ORIGINS` | `app/main.py` |

## Запуск

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
pytest -v --cov=app
```

Тесты сами задают случайный `SECRET_KEY`. Чтобы запустить сервер, создайте `.env` по образцу `.env.example` (ключ не короче 32 символов, например `python -c "import secrets; print(secrets.token_urlsafe(48))"`) и выполните `uvicorn app.main:create_app --factory --env-file .env`. Файл `.env` в репозиторий не попадает.

CI на каждый push и pull request запускает `ruff` и `pytest` с порогом покрытия 90 %.
