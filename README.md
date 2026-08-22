# 🏨 Booking Service API

[English](#english) | [Русский](#russian)

<a name="english"></a>

## 🇬🇧 English Description

Modern asynchronous API for room/hotel booking. Built with **FastAPI**, **SQLAlchemy 2.0**, and **Celery**. This project demonstrates an architectural approach to building scalable backend systems.

### 🚀 Key Technical Features

* **Race Condition Protection**: Implemented pessimistic locking using `SELECT FOR UPDATE` in PostgreSQL to prevent overbooking. Verified with concurrent integration tests.
* **Advanced Auth Flow**: Secure JWT-based authentication with **Access Tokens** in headers and **Refresh Tokens** in **HttpOnly Cookies**.
* **Redis Caching**: Redis-based caching for search results with **cache invalidation** on data updates.
* **Background Tasks**: Asynchronous PDF ticket generation and email notifications powered by **Celery** and **Redis**.
* **Testing**: Test coverage using **Pytest**.

### 🛠 Tech Stack

* **Framework:** FastAPI
* **Database:** PostgreSQL (SQLAlchemy 2.0 + Psycopg 3)
* **Task Queue:** Celery + Redis
* **Security:** Pwdlib (Argon2), PyJWT
* **Infrastructure:** Docker, Docker Compose, Alembic (Migrations)

---

<a name="russian"></a>

## 🇷🇺 Описание на русском

Современный асинхронный API для сервиса бронирования. Проект построен на **FastAPI**, **SQLAlchemy 2.0** и **Celery**, демонстрируя  архитектурный подход к созданию масштабируемых бэкенд-систем.

### 🚀 Ключевые технические особенности

* **Защита от Race Condition**: Реализованы пессимистичные блокировки `SELECT FOR UPDATE` в PostgreSQL для предотвращения овербукинга (двойного бронирования). Решение подтверждено интеграционными тестами.
* **Продвинутая авторизация**: Безопасная система на базе JWT с **Access токенами** в заголовках и **Refresh токенами** в **HttpOnly Cookies**.
* **Кэширование**: Использование Redis для кэширования результатов поиска с механизмом **инвалидации кэша** при изменении данных.
* **Фоновые задачи**: Асинхронная генерация PDF-билетов и отправка Email-уведомлений через **Celery** и **Redis**.
* **Тестирование**: Покрытие тестами с помощью **Pytest**.
* **Современный инструментарий**: Использование **Astral `uv`** для максимально быстрого и детерминированного управления зависимостями.

---

## 🏗 Architecture / Архитектура

The project follows the **Service-Repository** pattern:
Проект следует паттерну **Service-Repository**:

1. **Routers**: API endpoints & Dependency Injection.
2. **Services**: Business logic, cache management, Celery tasks.
3. **Repositories**: Encapsulated SQLAlchemy queries.
4. **Models/Schemas**: SQLAlchemy models and Pydantic v2 schemas.

---

## 🚦 Quick Start / Быстрый запуск

### 1. Prerequisites / Предварительные требования

* Docker & Docker Compose

### 2. Run / Запуск

```bash
# Clone the repo / Клонировать репозиторий
git clone https://github.com/felen000/booking-service.git
cd booking-service

# Create .env from example / Создать .env из примера
cp .env.example .env

# Start the stack / Запустить проект
docker compose up --build
```

* **Swagger UI:** `http://localhost:8000/docs`

---

## 🧪 Testing / Тестирование

```bash
# Running tests inside the container / Запуск тестов внутри контейнера
docker compose exec app pytest
```

---

## 📈 Technical Deep Dive: Race Condition Handling / Технический разбор: Обработка состояния гонки

**Problem:** Two users try to book the last room simultaneously.
**Проблема:** Два пользователя одновременно пытаются забронировать последний номер.

**Solution:** We lock the specific room row at the start of the transaction.
**Решение:** Мы блокируем конкретную строку комнаты в начале транзакции.

```python
# app/repositories/rooms.py
async def get_by_id_for_update(self, room_id: int) -> RoomModel | None:
    # This locks the row until the transaction is committed
    # Это блокирует строку до момента коммита транзакции
    stmt = select(RoomModel).where(RoomModel.id == room_id).with_for_update()
    result = await self.session.execute(stmt)
    return result.scalar_one_or_none()
```

---

### 👨‍💻 Author / Автор

[felen000](https://github.com/felen000)

---

