import os
import re
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# --- Función de limpieza de datos ---
def clean_book_data(stock, price_excl, price_incl, tax):
    # Stock: extraer el número dentro de "(XX available)"
    try:
        match = re.search(r"\((\d+)", stock) if stock else None
        stock_val = int(match.group(1)) if match else 0
    except:
        stock_val = 0

    # Precios: quitar "£" y convertir a float
    def parse_price(value):
        try:
            return float(value.replace("£", "").strip()) if value else 0
        except:
            return 0

    price_excl_val = parse_price(price_excl)
    price_incl_val = parse_price(price_incl)
    tax_val = parse_price(tax)

    return stock_val, price_excl_val, price_incl_val, tax_val


# --- Conexión a la base normalizada ---
pg_url = os.getenv("POSTGRES_URL")
conn_norm = psycopg2.connect(pg_url)
cur_norm = conn_norm.cursor()

# --- Conexión a la base estrella ---
pg_url_star = os.getenv("POSTGRES_URL_STAR")
conn_star = psycopg2.connect(pg_url_star)
cur_star = conn_star.cursor()

# --- 1. Copiar categorías ---
cur_norm.execute("SELECT id, name FROM categories;")
categories = cur_norm.fetchall()

for cat_id, name in categories:
    cur_star.execute("""
        INSERT INTO dim_category (category_id, name)
        VALUES (%s, %s)
        ON CONFLICT (category_id) DO NOTHING;
    """, (cat_id, name))

# --- 2. Copiar libros ---
cur_norm.execute("SELECT id, item_id, title, upc, product_type FROM books;")
books = cur_norm.fetchall()

for book in books:
    book_id, item_id, title, upc, product_type = book
    cur_star.execute("""
        INSERT INTO dim_book (book_id, item_id, title, upc, product_type)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (book_id) DO NOTHING;
    """, (book_id, item_id, title, upc, product_type))

# --- 3. Copiar hechos ---
cur_norm.execute("""
    SELECT id, stock, stars, price_excl_tax, price_incl_tax, tax, num_reviews, category_id
    FROM books;
""")
sales = cur_norm.fetchall()

for sale in sales:
    book_id, stock, stars, price_excl, price_incl, tax, num_reviews, category_id = sale
    
    # Limpiar datos con la función
    stock_val, price_excl_val, price_incl_val, tax_val = clean_book_data(
        stock, price_excl, price_incl, tax
    )

    cur_star.execute("""
        INSERT INTO fact_sales (stock, stars, price_excl_tax, price_incl_tax, tax, num_reviews, category_id, book_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (stock_val, stars, price_excl_val, price_incl_val, tax_val, num_reviews, category_id, book_id))

# --- Guardar cambios y cerrar conexiones ---
conn_star.commit()
cur_norm.close()
cur_star.close()
conn_norm.close()
conn_star.close()

print("Datos migrados de la normalizada a la estrella correctamente.")
