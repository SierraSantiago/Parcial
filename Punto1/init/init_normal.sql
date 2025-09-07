CREATE DATABASE booksdb;

CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    item_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    stock VARCHAR(100),
    stars VARCHAR(20),
    description TEXT,
    upc VARCHAR(50),
    product_type VARCHAR(50),
    price_excl_tax VARCHAR(50),
    price_incl_tax VARCHAR(50),
    tax VARCHAR(50),
    num_reviews INT,
    category_id INT REFERENCES categories(id)
);
