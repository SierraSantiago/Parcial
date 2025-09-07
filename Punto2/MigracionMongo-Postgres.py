from pymongo import MongoClient
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# ============================
# Conexión Mongo
# ============================
mongo_client = MongoClient(os.getenv("MONGO_URL"))
mongo_db = mongo_client["Library"]
mongo_collection = mongo_db["books"]

# ============================
# Conexión Postgres
# ============================
# Usando la URL del .env
pg_conn = psycopg2.connect(os.getenv("POSTGRES_URL"))
pg_cur = pg_conn.cursor()

# ============================
# Función para categorías
# ============================
def get_or_create_category(category_name):
    pg_cur.execute("SELECT id FROM categories WHERE name = %s", (category_name,))
    result = pg_cur.fetchone()
    if result:
        return result[0]
    else:
        pg_cur.execute(
            "INSERT INTO categories (name) VALUES (%s) RETURNING id",
            (category_name,),
        )
        category_id = pg_cur.fetchone()[0]
        pg_conn.commit()
        return category_id

# ============================
# Migración de libros
# ============================
for book in mongo_collection.find():
    category_id = get_or_create_category(book["Category"])

    pg_cur.execute(
        """
        INSERT INTO books (
            item_id, title, stock, stars, description, upc, product_type,
            price_excl_tax, price_incl_tax, tax, num_reviews, category_id
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            book.get("ItemID"),
            book.get("Title"),
            book.get("Stock"),
            book.get("Stars"),
            book.get("Description"),
            book.get("UPC"),
            book.get("Product Type"),
            book.get("Price (excl. tax)"),
            book.get("Price (incl. tax)"),
            book.get("Tax"),
            int(book.get("Number of reviews", 0)),
            category_id,
        ),
    )
    pg_conn.commit()

print("✅ Migración completada")

# ============================
# Cierre de conexiones
# ============================
pg_cur.close()
pg_conn.close()
mongo_client.close()
