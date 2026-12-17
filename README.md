# Лабораторна робота №8. ORM. Зв'язки

**Гілка:** [lab8](https://github.com/elw1ng/flask-app-lab/tree/lab8)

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
