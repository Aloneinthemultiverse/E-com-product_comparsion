# E-commerce Product Comparison (Python scrapers + data structures)

A command-line tool that searches the same product on several Indian shopping sites and ranks the results with classic data structures and algorithms.

## What it does
- **Scrapers** (Selenium + BeautifulSoup): Amazon, Flipkart, Myntra, Snapdeal and ShopClues, run in parallel with a thread pool. Each result becomes a `Product` (name, price, discount, rating, link, site).
- **Heap sorting** (`heap.py`): top products by price (both directions), rating or discount.
- **AVL tree** (`avl_tree.py`): products keyed by price, so a price-range query walks only the matching subtree.
- **Rating-price score and greedy range query** (`recommdation.py`): ranks products inside a price range by a combined score, and fills missing ratings.
- **Budget knapsack** (`knapsack.py`): dynamic programming picks the set of products with the best total score that fits a budget.

## Tech stack
Python 3, Selenium with webdriver-manager (Chrome), BeautifulSoup, `concurrent.futures` thread pool, `logging`.

## Testing
No automated tests yet; the tool was checked by running live searches from the menu.

## Menu
1. Price high to low  2. Price low to high  3. Rating  4. Discount  5. Price-range query (top 10 by rating-price score)  6. Budget knapsack  7. Exit

## Run
```bash
pip install selenium webdriver-manager beautifulsoup4
python "main[11223].py"
```
Known issue: `main[11223].py` imports `amazon_scraper`, `other_scrapers`, `heap_sorting`, `recommendations`, `knapsack_dp` and `scraper_utils`, while the files are named `amazon_Scraper.py`, `additional_Scraper.py`, `heap.py`, `recommdation.py`, `knapsack.py` and `scraper_utilites.py`. Rename the files (or the imports) before running. Site layouts change often, so the CSS selectors may need updating.
