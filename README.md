# Лабораторна робота №7. Зв'язки. Міграції (Relations & Migrations)

Вебзастосунок для керування товарами на Flask із використанням SQLAlchemy 2.0, Flask-SQLAlchemy та Flask-Migrate: моделі `Product` і `Category` зі зв'язком один-до-багатьох (one-to-many), міграції схеми з конвенцією найменування обмежень, ручна міграція для вставки даних.

## 1. Гілка виконання роботи

**[github.com/elw1ng/flask-app-lab/tree/lab7](https://github.com/elw1ng/flask-app-lab/tree/lab7)**

## 2. Частина 1 — модель Product і початкова міграція

Створено модель `Product` (id, name String(100) NOT NULL, price Float NOT NULL) у `app/products/models.py`. Виконано `flask db init` (вже було виконано раніше — не повторюємо), `flask db migrate -m "Add Product"` та `flask db upgrade`. У БД додано два продукти через Flask Shell: Pc (700.00) і MAC (500.00).

## 3. Частина 2 — модель Category і зв'язок один-до-багатьох

Створено модель `Category` (id, name String(128) UNIQUE NOT NULL) зі зв'язком `products` back_populates до `Product`; у `Product` додано поле `category_id` ForeignKey → `categories.id` та відношення `category`. Виконано `flask db migrate -m "Add category"`, виправлено ім'я FK-обмеження у файлі міграції (None → 'category_id') і застосовано `flask db upgrade`. Перевірено: `flask db check` — «No new upgrade operations detected». При відкаті виявлено помилку при видаленні обмеження, виправлено `drop_constraint(..., type_='foreignkey')` у downgrade і повторно виконано `flask db downgrade` (успішно).

## 4. Частина 3 — конвенція найменування обмежень

У `app/__init__.py` додано MetaData з naming_convention для Base: ix, uq, ck, fk, pk (pk → 'pk_%(table_name)s', uq → 'uq_%(table_name)s_%(column_0_name)s', fk → 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s' тощо). Після відкату (Частина 2) видалено застарілий файл міграції `a0b8f9f3ea3c_add_category.py` і створено нову міграцію `flask db migrate -m "Add category attempt #2"` — у файлі коректно згенеровано обмеження `pk_categories`, `uq_categories_name` та FK `fk_products_category_id_categories`. Застосовано `flask db upgrade`; `flask db check` підтверджує синхронізацію («No new upgrade operations detected»).

## 5. Частина 4 — поле active у Product

У моделі додано `active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)`. Команда `flask db check` повертає помилку «New upgrade operations detected» (очікувано). Створено міграцію `flask db migrate -m "Add active column to products"` — у файлі згенеровано просте додавання колонки без server_default. Команда `flask db upgrade` завершилася помилкою «Cannot add a NOT NULL column with default value NULL» (очікувано). У файл міграції додано `server_default=sa.true()` до нової колонки; після цього `flask db check` показує «Target database is not up to date», `flask db current` → 095c452fd751, `flask db heads` → e205d8ba5cee (розбіжність очікувана). Застосовано `flask db upgrade` — успішно; `flask db check` підтверджує синхронізацію.

## 6. Частина 5 — заповнення БД через Flask Shell

Через `flask shell` додано: iPhone 15 (999.99, active=True за замовчуванням) та Gaming Laptop (1500.00, active=False, category=Laptops). Перевірено зв'язки: `product.category.name` → 'Laptops'; `laptops.products` → ['Gaming Laptop'].

## 7. Частина 6 — поле created_at у Product

У моделі додано `created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)`. Створено міграцію `flask db migrate -m "Add created_at"` — у файлі згенеровано просте додавання колонки без server_default. Команда `flask db upgrade` завершилася помилкою «Cannot add a NOT NULL column with default value NULL» (очікувано). У файл міграції додано `server_default=sa.text("CURRENT_TIMESTAMP")`; застосовано `flask db upgrade` — успішно. Потім виконано відкат `flask db downgrade` і видалено файл міграції, у моделі змінено поле на `server_default=func.now()` (from sqlalchemy import func). Створено нову міграцію `flask db migrate -m "Add created_at with server_default"` — у файлі коректно згенеровано `server_default=sa.text('(CURRENT_TIMESTAMP)')`; застосовано `flask db upgrade` — успішно, усі продукти мають значення created_at (заповнене CURRENT_TIMESTAMP для існуючих рядків).

## 8. Частина 7 — ручна міграція для вставки даних

Оскільки модель і БД вже синхронізовані, Alembic не генерує нову міграцію через `flask db migrate`. Створено порожній файл командою `flask db revision -m "Insert data into products table"` і вручну замінено функції upgrade()/downgrade() кодом bulk_insert (за зразком із посилання у завданні, адаптованим до поточного стану БД: id категорій визначаються динамічно через SELECT, оскільки 'Laptops' уже займає id=1). Застосовано `flask db upgrade` — успішно; дані з'явилися у таблицях (Electronics/Books/Clothing + Laptop, Smartphone LG, Novel, T-Shirt).

## 9. Остаточні скріни: схема таблиць та дані БД

### Схема таблиць

![Схема таблиць categories і products у DB Browser for SQLite](docs/screenshots/lab7/database-schema.png)

```sql
CREATE TABLE "products" (
    id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    price FLOAT NOT NULL,
    category_id INTEGER,
    active BOOLEAN DEFAULT 1 NOT NULL,
    created_at DATETIME DEFAULT (CURRENT_TIMESTAMP) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_products_category_id_categories FOREIGN KEY(category_id) REFERENCES categories (id)
);

CREATE TABLE "categories" (
    id INTEGER NOT NULL,
    name VARCHAR(128) NOT NULL,
    CONSTRAINT pk_categories PRIMARY KEY (id),
    CONSTRAINT uq_categories_name UNIQUE (name)
);
```

### Дані у таблиці products

![Рядки таблиці products у DB Browser for SQLite](docs/screenshots/lab7/products-data.png)

| id | name | price | active | created_at | category |
|----|------|-------|--------|-----------|----------|
| 1 | Pc | 700.00 | True | 2026-12-16 00:59:43 | — |
| 2 | MAC | 500.00 | True | 2026-12-16 00:59:43 | — |
| 3 | iPhone 15 | 999.99 | True | 2026-12-16 00:59:43 | — |
| 4 | Gaming Laptop | 1500.00 | False | 2026-12-16 00:59:43 | Laptops |
| 5 | Laptop | 1200.00 | True | 2026-12-16 01:14:35 | Electronics |
| 6 | Smartphone LG | 800.00 | True | 2026-12-16 01:14:35 | Electronics |
| 7 | Novel | 20.00 | True | 2026-12-16 01:14:35 | Books |
| 8 | T-Shirt | 25.00 | False | 2026-12-16 01:14:35 | Clothing |

### Дані у таблиці categories

![Рядки таблиці categories у DB Browser for SQLite](docs/screenshots/lab7/categories-data.png)

| id | name |
|----|------|
| 1 | Laptops |
| 2 | Electronics |
| 3 | Books |
| 4 | Clothing |

## 10. Остаточний скрін історії міграцій (`flask db history`)

![Перевірка стану бази та історія міграцій Flask-Migrate](docs/screenshots/lab7/migration-history.png)

```text
d5bb76ea0234 -> 6442a7bfe12b (head), Insert data into products table
e205d8ba5cee -> d5bb76ea0234, Add created_at with server_default
095c452fd751 -> e205d8ba5cee, Add active column to products
be6656dec10a -> 095c452fd751, Add category attempt #2
2335d3ce348c -> be6656dec10a, Add Product
31d0b28c363c -> 2335d3ce348c, add is_active, author
<base> -> 31d0b28c363c, Initial migration
```

## Лабораторна робота №8. ORM. Зв'язки

### 7. Дописи для кожного користувача

У моделі `User` зберігаються `username`, `email` і пароль у вигляді хешу. У `Post` поле `author` замінене зовнішнім ключем `user_id`; двосторонній зв'язок доступний через `User.posts` та `Post.user`.

![Вивід дописів користувачів з id 2 та id 1 у Flask Shell](docs/screenshots/lab8/lab8_1.png)

### 8, 11 і 12. Автори, вибір тегів та їх показ

Форма поста завантажує список авторів і тегів із БД. Автор вибирається зі списку, а поле `SelectMultipleField` дає змогу прив'язати кілька тегів. Сторінка допису відображає збережені теги стилізованими мітками.

![Форма створення допису з вибором автора та тегів](docs/screenshots/lab8/lab8_2.png)

![Сторінка допису зі збереженими тегами](docs/screenshots/lab8/lab8_3.png)

### 9 і 10. Зв'язок Post і Tag багато-до-багатьох

Зв'язок реалізовано через асоціативну таблицю `post_tags` із складеним первинним ключем `post_id`, `tag_id`. Обидві моделі мають двосторонні відношення `back_populates`. У Shell тег додається до поста через `append()`; далі перевіряються теги поста та пости вибраного тегу.

![Додавання тегу через append та перевірка зв'язків у Flask Shell](docs/screenshots/lab8/lab8_5.png)

### 13. Оптимізація завантаження зв'язків

Для порівняння використовувалися два запити. Журнал SQL увімкнено через `SQLALCHEMY_ECHO` до ініціалізації Flask-SQLAlchemy; повний приклад є у [scripts/lab8_query_demo.py](scripts/lab8_query_demo.py).

Без попереднього завантаження:

```python
stmt = select(Post).order_by(Post.id.desc())
posts = session.scalars(stmt).all()

for post in posts:
    print(post.title, post.user.username, [tag.name for tag in post.tags])
```

З `joinedload()` для автора та `selectinload()` для тегів:

```python
stmt = (
    select(Post)
    .options(joinedload(Post.user), selectinload(Post.tags))
    .order_by(Post.id.desc())
)
posts = session.scalars(stmt).all()

for post in posts:
    print(post.title, post.user.username, [tag.name for tag in post.tags])
```

Для п'яти дописів без eager loading виконується вісім SELECT: один запит дописів, два запити різних авторів і п'ять запитів тегів. Оптимізований запит виконує два SELECT.

| Варіант запиту | Кількість дописів | Кількість SELECT |
|---|---:|---:|
| Без `.options()` | 5 | 8 |
| Із `joinedload()` та `selectinload()` | 5 | 2 |

![SQL-журнал, результати та підрахунок запитів для обох варіантів](docs/screenshots/lab8/lab8_4.png)
