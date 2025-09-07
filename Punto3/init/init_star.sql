CREATE DATABASE booksdb_star;

CREATE TABLE IF NOT EXISTS dim_category (
    category_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_book (
    book_id SERIAL PRIMARY KEY,
    item_id INT,
    title VARCHAR(255),
    upc VARCHAR(50),
    product_type VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS fact_sales (
    fact_id SERIAL PRIMARY KEY,
    stock INT,
    stars VARCHAR(20),
    price_excl_tax NUMERIC,
    price_incl_tax NUMERIC,
    tax NUMERIC,
    num_reviews INT,
    category_id INT REFERENCES dim_category(category_id),
    book_id INT REFERENCES dim_book(book_id)
);
