from flask import Flask, render_template, request
from seleniumbase import Driver
import time
import re

app = Flask(__name__)


def clean_price(text):
    if not text:
        return None
    nums = re.findall(r'\d+', text.replace(',', ''))
    return int(nums[0]) if nums else None

def scrape_prices(medicine):


    driver = Driver(uc=True)
    
    links = {
        "Apollo": f"https://www.apollopharmacy.in/search-medicines/{medicine}",
        "PharmEasy": f"https://pharmeasy.in/search/all?name={medicine}",
        "NetMeds": f"https://www.netmeds.com/products?q={medicine}"
    }

    results = []

    for site, url in links.items():
        try:
            driver.get(url)
            time.sleep(6)

            if site == "Apollo":
                price_text = driver.get_text("div[class*='aV_']")
            elif site == "PharmEasy":
                price_text = driver.get_text("div[class*='ProductCard_ourPrice']")
            elif site == "NetMeds":
                price_text = driver.get_text("span.priceDisplay")

            final_price = clean_price(price_text)

        except Exception:
            final_price = None

        results.append({
            "pharmacy": site,
            "price": final_price,
            "link": url
        })

    driver.quit()

    # Find cheapest price
    prices = [r["price"] for r in results if r["price"] is not None]
    cheapest = min(prices) if prices else None

    return results, cheapest


@app.route("/", methods=["GET", "POST"])
def home():
    results = None
    cheapest = None

    if request.method == "POST":
        medicine = request.form["medicine"]
        results, cheapest = scrape_prices(medicine)

    return render_template("index.html", results=results, cheapest=cheapest)


if __name__ == "__main__":
    app.run(debug=True)