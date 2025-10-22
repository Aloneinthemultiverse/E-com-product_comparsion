"""
Additional E-commerce Scrapers
Myntra, Snapdeal, and ShopClues implementations
"""

import logging
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from product import Product
from scraper_utils import setup_driver, smart_scroll, parse_price


def scrape_myntra(query, max_results=10):
    """Scrapes Myntra for given product query"""
    products = []
    driver = setup_driver()
    query = query.replace(" ", "-")
    url = f"https://www.myntra.com/{query}"
    logging.info(f"Scraping Myntra: {url}")
    driver.get(url)

    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "li.product-base"))
        )
        soup = smart_scroll(driver, scroll_count=8, pause=2)
        items = soup.select("li.product-base")[:max_results]

        for item in items:
            try:
                name_tag = item.select_one("h4.product-product")
                name = name_tag.text.strip() if name_tag else "N/A"

                link_tag = item.select_one("a")
                link_href = link_tag.get("href", "") if link_tag else ""
                if link_href.startswith("/"):
                    link = "https://www.myntra.com" + link_href
                elif link_href.startswith("http"):
                    link = link_href
                else:
                    link = "https://www.myntra.com/" + link_href

                price_tag = item.select_one("span.product-discountedPrice")
                price = parse_price(price_tag.text.strip() if price_tag else "N/A")

                original_price_tag = item.select_one("span.product-strike")
                discount = "N/A"
                if original_price_tag:
                    old_price = parse_price(original_price_tag.text.strip())
                    if old_price != "N/A" and price != "N/A" and old_price > price:
                        discount = f"{round(((old_price-price)/old_price)*100)}% off"

                rating_tag = item.select_one("div.product-ratingsContainer span")
                rating = rating_tag.text.strip() if rating_tag else "N/A"

                if name != "N/A" and price != "N/A":
                    products.append(Product(name, price, discount, rating, link, "Myntra"))

            except Exception:
                continue

    finally:
        driver.quit()
    return products[:max_results]


def scrape_snapdeal(query, max_results=10):
    """Scrapes Snapdeal for given product query"""
    products = []
    driver = setup_driver()
    query = query.replace(" ", "%20")
    url = f"https://www.snapdeal.com/search?keyword={query}"
    logging.info(f"Scraping Snapdeal: {url}")
    driver.get(url)

    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.product-tuple-listing"))
        )
        soup = smart_scroll(driver, scroll_count=8, pause=2)
        items = soup.select("div.product-tuple-listing")[:max_results]

        for item in items:
            try:
                name_tag = item.select_one("p.product-title")
                name = name_tag.text.strip() if name_tag else "N/A"

                link_tag = item.find("a", href=True)
                link = link_tag['href'] if link_tag else "N/A"

                price_tag = item.select_one("span.lfloat.product-price")
                price = parse_price(price_tag.text.strip() if price_tag else "N/A")

                original_price_tag = item.select_one("span.lfloat.product-desc-price.strike")
                discount = "N/A"
                if original_price_tag:
                    old_price = parse_price(original_price_tag.text.strip())
                    if old_price != "N/A" and price != "N/A" and old_price > price:
                        discount = f"{round(((old_price-price)/old_price)*100)}% off"

                rating = "N/A"
                for selector in [
                    "span.rating-num", "div.rating-stars span", "span.rat-text",
                    "div.product-rating span", "span.ratingText", "p.ratingText"
                ]:
                    rating_tag = item.select_one(selector)
                    if rating_tag and rating_tag.text.strip():
                        match = re.search(r'\d*\.?\d+', rating_tag.text.strip())
                        if match:
                            rating = match.group()
                            break
                if rating == "N/A":
                    stars = item.select_one("span.filled-stars")
                    if stars and "style" in stars.attrs:
                        match = re.search(r'width:(\d+)%', stars["style"])
                        if match:
                            rating = str(round(int(match.group(1))/20, 1))

                if name != "N/A" and price != "N/A":
                    products.append(Product(name, price, discount, rating, link, "Snapdeal"))

            except Exception:
                continue

    finally:
        driver.quit()
    return products[:max_results]


def scrape_shopclues(query, max_results=10):
    """Scrapes ShopClues for given product query"""
    products = []
    driver = setup_driver()
    query = query.replace(" ", "+")
    url = f"https://www.shopclues.com/search?q={query}"
    logging.info(f"Scraping ShopClues: {url}")
    driver.get(url)

    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.column.col3"))
        )
        soup = smart_scroll(driver, scroll_count=8, pause=2)
        items = soup.select("div.column.col3")[:max_results]

        for item in items:
            try:
                name_tag = item.select_one("h2")
                name = name_tag.text.strip() if name_tag else "N/A"

                link_tag = item.find("a", href=True)
                href = link_tag['href'] if link_tag else "#"
                if href.startswith("//"):
                    link = "https:" + href
                elif href.startswith("/"):
                    link = "https://www.shopclues.com" + href
                else:
                    link = href

                price_tag = item.select_one("span.p_price")
                price = parse_price(price_tag.text.strip() if price_tag else "N/A")

                original_price_tag = item.select_one("span.old_prices")
                discount = "N/A"
                if original_price_tag:
                    old_price = parse_price(original_price_tag.text.strip())
                    if old_price != "N/A" and price != "N/A" and old_price > price:
                        discount = f"{round(((old_price-price)/old_price)*100)}% off"

                rating = "N/A"
                for selector in [
                    "span.rating", "div.ratings span", "span.rating-stars",
                    "div.rating-block span", "span.prd_rating", "span.rating_value"
                ]:
                    rating_tag = item.select_one(selector)
                    if rating_tag and rating_tag.text.strip():
                        match = re.search(r'\d*\.?\d+', rating_tag.text.strip())
                        if match:
                            rating = match.group()
                            break

                if name != "N/A" and price != "N/A":
                    products.append(Product(name, price, discount, rating, link, "ShopClues"))

            except Exception:
                continue

    finally:
        driver.quit()
    return products[:max_results]