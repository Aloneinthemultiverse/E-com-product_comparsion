"""
E-commerce Price Comparison Tool
Main program with menu-driven interface
"""

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

from amazon_scraper import scrape_amazon
from flipkart_scraper import scrape_flipkart
from other_scrapers import scrape_myntra, scrape_snapdeal, scrape_shopclues
from heap_sorting import sort_by_price_asc, sort_by_price_desc, sort_by_rating, sort_by_discount
from recommendations import get_rating_price_recommendations, greedy_range_query, impute_na_ratings
from knapsack_dp import budget_knapsack_dp


# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def display_menu():
    """Displays main menu options"""
    print("\n" + "="*60)
    print("PRODUCT COMPARISON OPTIONS")
    print("="*60)
    print("1) Price (High to Low)")
    print("2) Price (Low to High)")
    print("3) Rating (High to Low)")
    print("4) Discount (High to Low)")
    print("5) Price Range Query (Top 10 by Rating-Price Score)")
    print("6) Budget Knapsack (Maximize Score within Budget)")
    print("7) Exit")
    print("="*60)
    return input("Enter choice (1-7): ").strip()


def handle_range_query(products):
    """Handles user input for price range query"""
    try:
        min_price = input("Enter minimum price (Rs.): ").strip()
        max_price = input("Enter maximum price (Rs.): ").strip()
        min_price = float(min_price)
        max_price = float(max_price)
        
        if min_price < 0 or max_price < 0:
            print("Prices must be non-negative.")
            return [], None, None
        if min_price > max_price:
            print("Minimum price cannot exceed maximum price.")
            return [], None, None
        
        top_products, valid_count = greedy_range_query(products, min_price, max_price)
        return top_products, min_price, max_price

    except ValueError:
        print("Invalid input. Please enter numeric values for prices.")
        return [], None, None


def handle_budget_knapsack(products):
    """Handles user input for budget knapsack optimization"""
    try:
        budget = int(input("Enter budget (Rs.): ").strip())
        max_items = int(input("Max number of products: ").strip())
        
        if budget <= 0 or max_items <= 0:
            print("Budget and max items must be positive!")
            return [], 0, 0, 0, 0
        
        selected_products, total_score, total_cost = budget_knapsack_dp(products, budget, max_items)
        return selected_products, total_score, total_cost, budget, max_items
        
    except ValueError:
        print("Please enter valid numbers!")
        return [], 0, 0, 0, 0


def display_products(products, choice, **kwargs):
    """Displays product results based on choice"""
    if not products:
        print("\nNo products available for this criterion.")
        return
    
    print("\n" + "="*60)
    
    if choice == "6":
        total_score = kwargs.get('total_score', 0)
        total_cost = kwargs.get('total_cost', 0)
        budget = kwargs.get('budget', 0)
        max_items = kwargs.get('max_items', 0)
        
        print("BUDGET KNAPSACK OPTIMIZATION RESULTS")
        print(f"Budget: Rs.{budget} | Max Items: {max_items}")
        print(f"Selected: {len(products)} items | Total Cost: Rs.{total_cost}")
        print(f"Total Score: {total_score:.2f}")
    elif choice == "5":
        min_price = kwargs.get('min_price', 0)
        max_price = kwargs.get('max_price', 0)
        print(f"PRODUCTS IN RANGE Rs.{min_price:.2f} - Rs.{max_price:.2f}")
    
    print("="*60)
    
    if choice in ["1", "2", "3", "4"] and len(products) < 10:
        print(f"Note: Only {len(products)} products available.\n")
    
    for i, product in enumerate(products, start=1):
        score_text = ""
        if hasattr(product, 'score'):
            score_text = f"Score: {product.score:.2f}"
        elif choice == "6" and hasattr(product, 'temp_score'):
            score_text = f"Score: {product.temp_score:.2f}"
        
        print(f"{i}. {product}{score_text}")


def main():
    """Main program execution"""
    print("="*60)
    print("E-COMMERCE PRICE COMPARISON TOOL")
    print("="*60)
    
    product_name = input("\nEnter product name to search: ").strip()
    logging.info(f"Searching for '{product_name}' across multiple platforms...\n")

    all_products = []
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        future_to_scraper = {
            executor.submit(scrape_amazon, product_name, 10): "Amazon",
            executor.submit(scrape_myntra, product_name, 10): "Myntra",
            executor.submit(scrape_snapdeal, product_name, 10): "Snapdeal",
            executor.submit(scrape_shopclues, product_name, 10): "ShopClues",
            executor.submit(scrape_flipkart, product_name, 10): "Flipkart"
        }
        
        for future in as_completed(future_to_scraper):
            try:
                products = future.result()
                all_products.extend(products)
                logging.info(f"{future_to_scraper[future]}: {len(products)} products scraped")
            except Exception as e:
                logging.error(f"Error in {future_to_scraper[future]}: {e}")

    if not all_products:
        print("\nNo products found. Please try a different search term.")
        return

    na_count, avg_rating = impute_na_ratings(all_products)
    print(f"\nImputed {na_count} missing ratings with average {avg_rating:.1f}")

    print("\n" + "="*60)
    print("RATING-PRICE RECOMMENDATIONS (Top 10 Products)")
    print("="*60)
    
    top_products, valid_count = get_rating_price_recommendations(all_products)
    if not top_products:
        print("No products available for recommendation.")
    else:
        if len(top_products) < 10:
            print(f"Note: Only {len(top_products)} products available.\n")
        for i, product in enumerate(top_products, start=1):
            print(f"{i}. {product}Score: {product.score:.2f}")
    
    print(f"\nTotal Valid Products: {valid_count}")
    print(f"Total Products Found: {len(all_products)}")

    while True:
        choice = display_menu()
        
        if choice == "1":
            top_products = sort_by_price_desc(all_products)
            print("\nTOP 10 PRODUCTS - SORTED BY PRICE (High to Low)")
            display_products(top_products, choice)
            
        elif choice == "2":
            top_products = sort_by_price_asc(all_products)
            print("\nTOP 10 PRODUCTS - SORTED BY PRICE (Low to High)")
            display_products(top_products, choice)
            
        elif choice == "3":
            top_products = sort_by_rating(all_products)
            print("\nTOP 10 PRODUCTS - SORTED BY RATING (High to Low)")
            display_products(top_products, choice)
            
        elif choice == "4":
            top_products = sort_by_discount(all_products)
            print("\nTOP 10 PRODUCTS - SORTED BY DISCOUNT (High to Low)")
            display_products(top_products, choice)
            
        elif choice == "5":
            top_products, min_price, max_price = handle_range_query(all_products)
            if min_price is not None and max_price is not None:
                display_products(top_products, choice, min_price=min_price, max_price=max_price)
            
        elif choice == "6":
            top_products, total_score, total_cost, budget, max_items = handle_budget_knapsack(all_products)
            if top_products:
                display_products(top_products, choice, total_score=total_score, 
                               total_cost=total_cost, budget=budget, max_items=max_items)
            else:
                print("\nNo valid selection possible for given budget!")
            
        elif choice == "7":
            print("\nThank you for using E-commerce Price Comparison Tool!")
            print("="*60)
            break
            
        else:
            print("Invalid choice. Please enter a number between 1 and 7.")


if __name__ == "__main__":
    main()