# Лабораторна робота 6. Контейнеризація застосунку з Docker

ПІБ: [Здрок Д.О.]
Група: [КНІТ-63М]
Дата: [05.12.2025]

## Docker-based Product Management API

REST API для додатка на основі FastAPI з управлінням базою даних продуктів, з використанням принципів **Clean Architecture** та архітектурним паттерном **Repository Pattern**. База даних і код застосунка контейнеризовані з використанням Docker.

## Функціональність

- Створення нового продукта
- Редагування продукта
- Видалення продукта
- Отримання даних одного продукта
- Отримання списку продуктів з пагінацією та фільтрацією за кількістю або ціною
- Зміна кількості наявних продуктів за ід
- Масова зміна ціни або кількості продуктів за масивом ід з дотриманням бізнес-логіки та валідацій

## Технології

- Python 3.11+
- FastAPI - вебфреймворк для створення API
- Pydantic - валідація даних
- Uvicorn - ASGI сервер
- PostgreSQL - база даних
- Docker - контейнер для бази даних та коду
- SQLAlchemy 2.0 - асинхронне виконання запитів
- Pytest - покриття unit та integration тестами

## Структура проєкту

```text
app/
├── api/
│ └── products.py
├── application/
│ └── product_service.py
├── core/
│ ├── config.py
│ └── dependencies.py
├── database/
│ └── session.py
├── domain/
│ ├── entities.py
│ └── repositories.py
├── infrastructure/
│ ├── database/
│ │ └── models.py
│ └── repositories/
│ └── product_repository.py
├── schemas/
│ └── product.py
└── main.py
screenshots/
tests/
├── unit/
│ └── test_product_service.py
└── integration/
└── test_products_api.py
venv/
.dockerignore
.env
.env.example
.gitignore
docker-compose.yml
Dockerfile
pytest.ini
README.md
requirements.txt
```

## Встановлення

1. Клонуйте репозиторій:

```bash
git clone https://github.com/omisterdemono/dockered-project.git
cd dockered-project
```

2. Створіть локальний .env з вказаними полями у .env.example. Заповніть потрібні значення для DB_USER, DB_PASS, DB_NAME, DB_HOST, DB_PORT

## Запуск

1. Запустіть проєкт за допомогою Docker:

```bash
docker-compose build
docker-compose up -d
```

2. Перевірте, що контейнери працюють, вивівши список усіх наявних контейнерів:

```bash
docker ps
```

3. Після додавання даних у базу, можна перевірити персистентність, перезапустивши контейнери:

```bash
docker-compose down
docker-compose up -d
```

Застосунок буде доступний за адресою: http://localhost:8000

## Документація API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Аналіз предметної області

### Таблиця ресурсів

| Ресурс  | Основні атрибути                                                     | Типи даних                                               |
| ------- | -------------------------------------------------------------------- | -------------------------------------------------------- |
| Product | id, created_at, updated_at, name, description, price, stock_quantity | UUID, datetime, datetime, string, string, float, integer |

### Обов'язкові та необов'язкові поля

- **Обов'язкові:** id, created_at, name, price, stock_quantity
- **Необов'язкові:** description, updated_at,
- **Автоматично згенеровані:** id, created_at, updated_at (default = null)

### API Endpoints

| Method | Endpoint                              | Description                                                                            |
| ------ | ------------------------------------- | -------------------------------------------------------------------------------------- |
| POST   | `/products/`                          | Create a new product                                                                   |
| GET    | `/products/`                          | Get list of products (pagination, filter by price, name and quantity)                  |
| GET    | `/products/{product_id}`              | Get product by ID                                                                      |
| PATCH  | `/products/{product_id}`              | Update product                                                                         |
| DELETE | `/products/{product_id}`              | Delete product                                                                         |
| POST   | `/products/{product_id}/reduce-stock` | Change quantity of product in stock by product ID                                      |
| POST   | `/products/bulk-update-prices`        | Update price for selected percent for array of products selected by ID with validation |

#### Таблиця endpoints

| HTTP метод | Шлях URI                                | Опис                                    | Статус-коди        |
| ---------- | --------------------------------------- | --------------------------------------- | ------------------ |
| GET        | /api/products/                          | Get all products (pagianted, filtrated) | 200                |
| GET        | /api/products/{product_id}              | Get one product                         | 200, 404           |
| POST       | /api/products                           | Create product                          | 201, 400, 409      |
| PATCH      | /api/products/{product_id}              | Update product                          | 200, 400, 404, 409 |
| DELETE     | /api/products/{product_id}              | Delete product                          | 204, 404           |
| POST       | /api/products/{product_id}/reduce-stock | Change quantity                         | 201, 400, 404      |
| POST       | /api/products/bulk-update-prices        | Change price for array of products      | 201, 400, 404      |

## Обґрунтування

- Іменники у множині — стандарт REST.
- GET — безпечний та ідемпотентний.
- POST → 201 Created.
- PATCH використовується для часткового оновлення.
- DELETE → 204 No Content.
- 400 — некоректні дані, 404 — ресурс не знайдено, 409 — конфлікт (наприклад, назва товару вже існує).
- Query-фільтри масштабовані та відповідають REST.

### Приклади використання

#### Отримання продукта

```json
GET /products/1
{
  "name": "Lemon",
  "description": "Shiny yellow fruit from Spain",
  "price": 1,
  "stock_quantity": 7,
  "id": 4,
  "created_at": "2025-11-30T14:34:28.937810Z",
  "updated_at": null
}
```

#### Створення продукта

```json
POST /products/
{
  "name": "Orange",
  "description": "Sweet fruit from Turkey",
  "price": 2.31,
  "stock_quantity": 20
}
```

#### Редагування продукта

```json
PATCH /products/1
{
  "name": "Orange",
  "description": "Sweet fruit from Turkey",
  "price": 2.31,
  "stock_quantity": 20
}
```

**Пояснення**: при створенні продукта, всі поля є обов'язковими, крім `description`, а при редагуванні - усі поля опціональні. Використовується метод PATCH, щоб змінити лише ті поля, які необхідно. При редагуванні також автоматично оновиться поле `updated_at`.

#### Список продуктів з фільтрацією

```json
GET /products/?skip=0&limit=100&min_price=1&min_quantity=10
[
  {
    "name": "Apple",
    "description": "Red apples from Ukraine",
    "price": 1.23,
    "stock_quantity": 10,
    "id": 5,
    "created_at": "2025-11-30T14:36:08.997700Z",
    "updated_at": null
  },
  {
    "name": "Orange",
    "description": "Sweet fruit from Turkey",
    "price": 2.31,
    "stock_quantity": 20,
    "id": 6,
    "created_at": "2025-11-30T14:36:35.779016Z",
    "updated_at": null
  }
]
```

**Пояснення**: користувач може ввести мінімальну кількість продуктів, які треба пропустити (за умовчанням 0), кількість продуктів до показу на сторінці, відфільтрувати продукти за мінімальною ціною (від введеного числа й більше), за кількістю на складі (від введеного числа й вище), або за назвою (виведуться всі продукти, де в назві є введене слово).

#### Оновлення кількості продукта

```json
POST products/6/reduce-stock?quantity=30
{
  "name": "Orange",
  "description": "Sweet fruit from Turkey",
  "price": 2.31,
  "stock_quantity": 4,
  "id": 6,
  "created_at": "2025-11-30T14:36:35.779016Z",
  "updated_at": "2025-11-30T14:39:11.305692Z"
}
```

**Пояснення**: користувач вводить ід продукта та кількість, на яку планує замінити існуючу `stock_quantity`, поле `updated_at` оновиться автоматично. Після успішного редагування, повернеться весь об'єкт з оновленням.

#### Масова зміна цін на продукти у відсотках

```json
POST /products/bulk-update-prices
[
  {
    "name": "Lemon",
    "description": "Shiny yellow fruit from Spain",
    "price": 1.1,
    "stock_quantity": 7,
    "id": 4,
    "created_at": "2025-11-30T14:34:28.937810Z",
    "updated_at": "2025-11-30T14:40:31.002447Z"
  },
  {
    "name": "Apple",
    "description": "Red apples from Ukraine",
    "price": 1.35,
    "stock_quantity": 10,
    "id": 5,
    "created_at": "2025-11-30T14:36:08.997700Z",
    "updated_at": "2025-11-30T14:40:31.002447Z"
  }
]
```

**Пояснення**: Користувач вводить масив ід продуктів, які хоче змінити, й відсоток, на скільки планує змінити ціну у всіх вказаних продуктах. Проводиться валідація, чи ціна продукту не буде змінена на 50% або більше, в іншому випадку виведеться помилка. Перевіряється також наявність продуктів. Якщо хоча б по одному продукту валідація не проходить, уся транзакція скасовується.

#### Фільтрація продуктів

```
GET http://localhost:8000/api/products/4
GET http://localhost:8000/api/products/?skip=0&limit=100&min_price=1&min_quantity=10
GET http://localhost:8000/api/products/?skip=0&limit=100&name=Lemon
```

## Запуск тестів

Усі тести можна запустити командою:

```bash
pytest -v
```

Для запуску тільки unit тестів:

```bash
pytest tests/unit -v
```

Для запуску з покриттям коду:

```bash
pip install pytest-cov
pytest --cov=app --cov-report=html
```

## Скріншоти

1. Контейнери запущені після `docker-compose up -d`
   ![Контейнери запущені](screenshots/docker_containers.jpg)

2. API працює за допомогою контейнерів (http://localhost:8000/docs#)
   ![API працює за допомогою контейнерів](screenshots/dockerized_api.jpg)

3. Створення продукта (POST api/products)
   ![Створення продукта](screenshots/create_api.jpg)

4. Редагування продукта (PATCH api/products/1)
   ![Редагування продукта](screenshots/update_api.jpg)

5. Отримання одного продукта (GET api/products/1)
   ![Отримання одного продукта](screenshots/get_one_api.jpg)

6. Отримання списку продуктів (GET api/products)
   ![Отримання списку продуктів](screenshots/get_all_api.jpg)

7. Видалення продукта (DELETE api/products/1)
   ![Видалення продукта](screenshots/delete_api.jpg)

8. Продукт не зайдено під час масового оновлення цін (Not found)
   ![Продукт не зайдено](screenshots/not_found_api.jpg)

9. Масове оновлення цін (POST /api/products/bulk-update-prices)
   ![Масове оновлення цін](screenshots/price_change_api.jpg)

10. Зміна кількості продуктів (POST /api/products/{product_id}/reduce-stock)
    ![Зміна кількості продуктів](screenshots/reduce_api.jpg)

11. Логи контенйера API
    ![Логи контенйера API](screenshots/docker_logs_api.jpg)

12. Логи контейнера PostgreSQL
    ![Логи контейнера PostgreSQL](screenshots/docker_logs_db.jpg)

13. Доступ через SQL
    ![Доступ через SQL](screenshots/sql_open.jpg)

14. Редагування через SQL
    ![Редагування через SQL](screenshots/sql_update.jpg)

15. Отримання одного продукта через SQL
    ![Отримання одного продукта через SQL](screenshots/sql_get_one.jpg)

16. Отримання списку продуктів через SQL
    ![Отримання списку продуктів через SQL](screenshots/sql_select.jpg)

17. Видалення через SQL
    ![Видалення через SQL](screenshots/sql_delete.jpg)

18. Додавання через SQL
    ![Додавання через SQL](screenshots/sql_add.jpg)

19. Результат тестування (unit, integration)
    ![Результат тестування](screenshots/test.jpg)

20. Персистентність контейнерів
    ![Персистентність контейнерів](screenshots/persistense.jpg)

## Реалізовані особливості

- **Валідація даних**: використано Pydantic Field з обмеженнями min_length, max_length
- **Пагінація**: параметри skip та limit для GET /products/
- **Фільтрація**: можливість фільтрувати за назвою, мінімальною ціною або кількістю продукта
- **Документація**: детальні описи всіх ендпоінтів
- **Обробка помилок**: коректні HTTP статус коди та повідомлення
- **Робота з реляційною базою даних**: використовується PostgreSQL
- **Робота з Docker**: база даних та застосунок контейнеризовані
- **Реалізація Repository Pattern**: архітектурний шаблон інкапсулює логіку доступу до даних
- **Асинхронність**: використовується SQLAlchemy для асинхронного виконання запитів
- **Бізнес-логіка**: Service layer відділяє бізнес-операції
- **Dependency Injection**:автоматичне створення та впровадження залежностей
- **Unit and integration tests**: створено та успішно пройдено тести, що перевіряють головний функціонал застосунку

## Контрольні запитання

**1. Які основні переваги контейнеризації додатків порівняно з традиційним розгортанням? Як Docker забезпечує ізоляцію процесів?**

- Контейнеризація дозволяє пакувати додаток з усіма його залежностями в єдиний образ, що забезпечує консистентність середовища на будь-якому сервері або машині розробника.
- Контейнери легші за віртуальні машини, швидше стартують і споживають менше ресурсів.
- Docker ізолює процеси за допомогою технологій Linux (namespaces, cgroups), що забезпечує незалежність файлової системи, мережі та процесів кожного контейнера від хоста та інших контейнерів.

---

**2. Поясніть призначення кожної інструкції у Dockerfile та чому важливий порядок їх розміщення для ефективного кешування.**

- `FROM` — визначає базовий образ, на якому будуватиметься контейнер.
- `WORKDIR` — задає робочу директорію для наступних інструкцій.
- `COPY requirements.txt .` — копіює файл з залежностями у контейнер.
- `RUN pip install -r requirements.txt` — встановлює залежності Python.
- `COPY . .` — копіює весь код додатка.
- `ENV` — задає змінні оточення всередині контейнера.
- `EXPOSE` — відкриває порт для доступу до сервісу.
- `CMD` — визначає команду запуску контейнера.

Порядок важливий для кешування: Docker кешує шари образу. Якщо спочатку копіювати код, а потім встановлювати залежності, будь-яка зміна у коді призведе до перевстановлення всіх пакетів. Копіювання `requirements.txt` перед кодом дозволяє повторно використовувати шари з вже встановленими залежностями, прискорюючи збірку.

---

**3. Як Docker Compose спрощує управління багатоконтейнерними додатками? Яка роль файлу docker-compose.yml?**

- Docker Compose дозволяє описати всі сервіси додатка (API, база даних, кеш, черги) у одному YAML-файлі.
- Файл `docker-compose.yml` містить конфігурацію сервісів, мереж, томів, залежностей між контейнерами, змінні оточення та порти.
- Однією командою `docker-compose up` можна побудувати, запустити та з’єднати всі сервіси, що спрощує розгортання і тестування багатоконтейнерних додатків.

---

**4. Чому важливо використовувати змінні оточення для конфігурації додатків? Які ризики пов'язані з хардкодингом конфігурації?**

- Змінні оточення дозволяють змінювати конфігурацію без зміни коду (параметри бази даних, порти, секрети, API-ключі).
- Це забезпечує безпечніше і більш гнучке розгортання в різних середовищах (розробка, тест, продакшн).
- Хардкодинг конфігурації призводить до ризиків:
  - необхідність змінювати код при зміні середовища,
  - потенційний витік секретів у репозиторій,
  - складність автоматизованого деплою.

---

**5. Як контейнери в Docker Compose взаємодіють між собою через мережу? Що використовується для DNS-резолюції?**

- Контейнери автоматично підключаються до внутрішньої мережі Docker Compose, що дозволяє їм спілкуватися один з одним через імена сервісів.
- DNS-резолюція забезпечується Docker — ім'я сервісу у `docker-compose.yml` виступає як DNS-ім’я, яке контейнер може використовувати для підключення до іншого сервісу (наприклад, `db` → база даних).

---

**6. Яка різниця між томами Docker та bind mounts? Коли варто використовувати кожен з цих підходів?**

- **Томи (Volumes)** — керовані Docker, зберігаються у спеціальній директорії Docker, добре підходять для збереження даних бази, логів, щоб дані залишались після видалення контейнера.
- **Bind mounts** — прив’язка конкретної директорії на хості до контейнера, зручна для розробки, коли потрібно, щоб зміни коду відображалися у контейнері без перезбірки.
- Використовують томи для персистентних даних і bind mounts для розробки та дебагу.

---

**7. Що таке багатоетапна побудова Docker образів і як вона допомагає оптимізувати розмір кінцевого образу?**

- Багатоетапна (multi-stage) збірка дозволяє створити проміжні образи для встановлення залежностей та компіляції, а в кінцевий образ копіювати лише необхідні артефакти.
- Це дозволяє:
  - зменшити розмір кінцевого образу,
  - не включати інструменти розробки та тимчасові файли,
  - прискорити збірку і покращити безпеку.

