# Лабораторна робота №6. ORM, SQLAlchemy та CRUD

Вебзастосунок для керування публікаціями на Flask із використанням SQLAlchemy 2.0, Flask-SQLAlchemy, Flask-Migrate, Flask-WTF, Blueprints, Jinja2 та Bootstrap 5.

## 1. Гілка виконання роботи

**[github.com/elw1ng/flask-app-lab/tree/lab6](https://github.com/elw1ng/flask-app-lab/tree/lab6)**

## 2. Частина 2 — робота з моделлю у Flask Shell

Створення таблиць через `db.create_all()`, додавання постів, SELECT-запити, видалення одного поста, перевірка результату та очищення бази через `db.drop_all()`.

![Виконання CRUD-операцій у Flask Shell](docs/screenshots/02-flask-shell-crud.png)

## 3. Частина 3 — міграції Flask-Migrate

### Початкова міграція

Виконано команди `flask db init`, `flask db migrate -m "Initial migration"` та `flask db upgrade`.

![Ініціалізація Flask-Migrate і початкова міграція](docs/screenshots/03-migrations-initial.png)

### Оновлення моделі

Після додавання полів `is_active` та `author` створено й застосовано другу міграцію. Команда `flask db current` підтверджує актуальний стан бази даних.

![Міграція полів is_active і author](docs/screenshots/04-migrations-update.png)

## 4. Частина 6 — ручне тестування інтерфейсу

### Додавання поста

Форма `/post/create` із заповненими полями заголовка, тексту, дати публікації, категорії та ознаки активності.

![Додавання нового поста](docs/screenshots/05-add-post.png)

### Редагування поста

Форма `/post/<id>/update` автоматично заповнюється наявними даними. Після зміни значень оновлення зберігаються в SQLite через SQLAlchemy ORM.

![Редагування існуючого поста](docs/screenshots/06-edit-post.png)

### Відображення постів

Сторінка `/post` відображає активні пости у вигляді карток, відсортованих за датою публікації у зворотному порядку.

![Список опублікованих постів](docs/screenshots/07-posts-list.png)

### Видалення поста

Маршрут `/post/<id>/delete` відображає сторінку підтвердження. Остаточне видалення виконується лише POST-запитом.

![Підтвердження видалення поста](docs/screenshots/08-delete-post.png)

## 5. Модульні тести

Тести розташовані в `tests/test_posts.py` та охоплюють створення, валідацію, визначення автора, перегляд списку й окремого поста, редагування, видалення й обробку 404. Додатково запущено тести попередніх лабораторних.

```bash
python -m unittest discover -s tests -v
```

**Результат: 15 тестів виконано успішно — OK.**

![Результат виконання модульних тестів](docs/screenshots/09-unit-tests.png)

## Запуск проєкту

```bash
python -m pip install -r requirements.txt
flask db upgrade
flask run
```

Після запуску список публікацій доступний за адресою `http://127.0.0.1:5000/post`.
