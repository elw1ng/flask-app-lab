"""Insert data into products table

Revision ID: 6442a7bfe12b
Revises: d5bb76ea0234
Create Date: 2026-12-16 03:09:42.533150

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column

# revision identifiers, used by Alembic.
revision = '6442a7bfe12b'
down_revision = 'd5bb76ea0234'
branch_labels = None
depends_on = None


def upgrade():
    # --- Описи таблиць для bulk_insert ---
    categories_table = table('categories', column('id', sa.Integer), column('name', sa.String))

    products_table = table('products',
        column('name', sa.String),
        column('price', sa.Float),
        column('active', sa.Boolean),
        column('category_id', sa.Integer),
    )

    # --- Вставка категорій ---
    op.bulk_insert(categories_table, [
        {'name': 'Electronics'},
        {'name': 'Books'},
        {'name': 'Clothing'},
    ])

    # --- Отримуємо id категорій для прив'язки продуктів (id залежать від поточного стану БД) ---
    conn = op.get_bind()
    electronics_id = conn.execute(sa.text("SELECT id FROM categories WHERE name='Electronics'")).scalar()
    books_id = conn.execute(sa.text("SELECT id FROM categories WHERE name='Books'")).scalar()
    clothing_id = conn.execute(sa.text("SELECT id FROM categories WHERE name='Clothing'")).scalar()

    # --- Вставка продуктів ---
    op.bulk_insert(products_table, [
        {'name': 'Laptop', 'price': 1200.0, 'active': True, 'category_id': electronics_id},
        {'name': 'Smartphone LG', 'price': 800.0, 'active': True, 'category_id': electronics_id},
        {'name': 'Novel', 'price': 20.0, 'active': True, 'category_id': books_id},
        {'name': 'T-Shirt', 'price': 25.0, 'active': False, 'category_id': clothing_id},
    ])


def downgrade():
   # Видаляємо тільки ці вставлені продукти та категорії

   # Видаляємо продукти по назвах
    op.execute("""
        DELETE FROM products
        WHERE name IN ('Laptop', 'Smartphone LG', 'Novel', 'T-Shirt');
    """)

   # Видаляємо категорії по назвах
    op.execute("""
        DELETE FROM categories
        WHERE name IN ('Electronics', 'Books', 'Clothing');
    """)
