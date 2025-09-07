from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from pymongo import MongoClient
import os

# Cargar las variables de entorno
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URL"))

db = client["Library"]
collection = db["books"]

# Configurar el driver
service = Service('/usr/bin/chromedriver')
driver = webdriver.Chrome(service=service)
driver.get('https://books.toscrape.com/index.html')

wait = WebDriverWait(driver, 10)



def scrape_books():
    ItemID = 0
    while True:
        # Esperar a que cargue la lista de libros
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'product_pod')))
        
        # Obtener todos los links de los libros en esta página
        books_links = driver.find_elements(By.CSS_SELECTOR, 'article.product_pod h3 a')
        
        for idx in range(len(books_links)):
            #volver a obtener la lista cada vez 
            books_links = driver.find_elements(By.CSS_SELECTOR, 'article.product_pod h3 a')
            book = books_links[idx]
            
            # Click en el libro
            book.click()
            
            # Esperar a que cargue la página del detalle
            wait.until(EC.presence_of_element_located((By.TAG_NAME, 'h1')))
            
            # Parsear 
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            title = soup.find('h1').text
            stock = soup.find('p', class_='instock availability').text.strip()
            starts = soup.find('p', class_='star-rating')['class'][1]
            description = soup.find('meta', attrs={"name": "description"})
            description = description['content'].strip() if description else "No description"
            upc = soup.find('th', text='UPC').find_next_sibling('td').text
            product_type = soup.find('th', text='Product Type').find_next_sibling('td').text
            price_excl_tax = soup.find('th', text='Price (excl. tax)').find_next_sibling('td').text
            price_incl_tax = soup.find('th', text='Price (incl. tax)').find_next_sibling('td').text
            tax = soup.find('th', text='Tax').find_next_sibling('td').text
            num_reviews = soup.find('th', text='Number of reviews').find_next_sibling('td').text
            category = soup.find('ul', class_='breadcrumb').find_all('li')[2].a.text
            
            # Guardar en MongoDB
            data ={
                "ItemID": ItemID,
                "Title": title,
                "Stock": stock,
                "Stars": starts,
                "Description": description,
                "UPC": upc,
                "Product Type": product_type,
                "Price (excl. tax)": price_excl_tax,
                "Price (incl. tax)": price_incl_tax,
                "Tax": tax,
                "Number of reviews": num_reviews,
                "Category": category
            }
            ItemID += 1
            
            collection.insert_one(data)
            
            # Solo print
            print(f'ItemId:{ItemID}, Título: {title}, Stock: {stock}, Estrellas: {starts}, Descripción: {description[:60]}..., UPC: {upc}, Tipo de producto: {product_type}, Precio (excl. tax): {price_excl_tax}, Precio (incl. tax): {price_incl_tax}, Tax: {tax}, Número de reseñas: {num_reviews}, Categoría: {category}')
            
            # Volver a la página de listado
            driver.back()
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'product_pod')))
        
        # Intentar ir a la siguiente página
        try:
            next_button = driver.find_element(By.CLASS_NAME, 'next').find_element(By.TAG_NAME, 'a')
            next_button.click()
        except:
            print("No hay más páginas.")
            break

scrape_books()  
