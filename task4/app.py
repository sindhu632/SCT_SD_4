from flask import Flask, render_template, request, send_file
import requests
from bs4 import BeautifulSoup
import csv
import os
import uuid

app = Flask(__name__)

# Function to scrape
def scrape_site(url):
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    # Try to find product containers
    for item in soup.find_all(["div", "article", "li"], class_=True):
        name, price, rating = None, None, None

        # Product name
        if item.find("h2"):
            name = item.find("h2").get_text(strip=True)
        elif item.find("h3"):
            name = item.find("h3").get_text(strip=True)
        elif item.find("a"):
            name = item.find("a").get_text(strip=True)

        # Price
        if item.find(class_="price") or item.find(class_="price_color"):
            price = item.find(class_=["price", "price_color"]).get_text(strip=True)

        # Rating
        if item.find(class_="star-rating"):
            rating = item.find(class_="star-rating")["class"][-1]
        elif "rating" in str(item).lower():
            rating = "⭐"

        if name and price:
            products.append({"name": name, "price": price, "rating": rating if rating else "N/A"})

    return products


@app.route("/", methods=["GET", "POST"])
def index():
    products, csv_file = [], None

    if request.method == "POST":
        url = request.form.get("url")
        products = scrape_site(url)

        # Save to CSV
        filename = f"output_{uuid.uuid4().hex}.csv"
        filepath = os.path.join("static", filename)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Product Name", "Price", "Rating"])
            for p in products:
                writer.writerow([p["name"], p["price"], p["rating"]])
        csv_file = filepath

    return render_template("index.html", products=products, csv_file=csv_file)


@app.route("/download/<path:filename>")
def download(filename):
    return send_file(filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
