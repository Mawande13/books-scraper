
import requests
import csv
from bs4 import BeautifulSoup

page_number = 1
all_books = []

rating_values = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

while page_number <= 50:

    # 1. Build URL
    if page_number == 1:
        url = "https://books.toscrape.com/"
    else:
        url = f"https://books.toscrape.com/catalogue/page-{page_number}.html"

    print("Scraping page:", page_number)

    # 2. Connect to website
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as error:
        print("Connection failed:", error)
        break

    # 3. Convert HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # 4. Find books
    books = soup.find_all("article", class_="product_pod")

    # 5. Extract information
    for book in books:

        title_element = book.find("h3").find("a")
        title = title_element["title"] if title_element else "Unknown"

        price_element = book.find("p", class_="price_color")

        if price_element:
            price_text = price_element.get_text(strip=True)
            price = float(price_text.replace("Â", "").replace("£", ""))
        else:
            price = None

        rating_element = book.find("p", class_="star-rating")

        if rating_element:
            rating_text = rating_element["class"][1]
            rating = rating_values.get(rating_text)
        else:
            rating = None

        availability_element = book.find(
            "p", class_="instock availability"
        )

        if availability_element:
            availability = availability_element.get_text(strip=True)
        else:
            availability = "Unknown"

        book_data = {
            "title": title,
            "price": price,
            "rating": rating,
            "availability": availability
        }

        all_books.append(book_data)

    # 6. Move to next page
    page_number += 1


# 7. Export after all pages
if all_books:

    with open("books.csv", "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["title", "price", "rating", "availability"]
        )

        writer.writeheader()
        writer.writerows(all_books)

    print("\nTotal books collected:", len(all_books))
    print("Data successfully exported!")

else:
    print("No books found.")
