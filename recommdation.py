"""
Product Recommendation System
Rating-price based scoring and greedy range queries
"""

import heapq
import math
from heap_sorting import parse_rating
from avl_tree import insert_avl, range_query_avl


def compute_rating_price_score(product):
    """
    Calculates rating-price score for a product
    Score = (rating^2) / log10(price)
    Higher score indicates better value
    """
    rating = parse_rating(product.rating)
    price = product.price
    if price <= 0:
        price = 1
    return (rating ** 2) / math.log10(price)


def get_rating_price_recommendations(products, max_results=10):
    """
    Recommends products based on rating-price score
    Uses max heap for efficient top-k selection
    
    Returns:
        top_products: List of recommended products
        valid_count: Total number of valid products
    """
    valid_products = [p for p in products if p.price != "N/A"]
    if not valid_products:
        return [], 0

    heap = []
    for i, product in enumerate(valid_products):
        score = compute_rating_price_score(product)
        heapq.heappush(heap, (-score, i, product))

    top_products = []
    for _ in range(min(max_results, len(heap))):
        if heap:
            score, j, product = heapq.heappop(heap)
            product.score = -score
            top_products.append(product)

    return top_products, len(valid_products)


def greedy_range_query(products, min_price, max_price, max_results=10):
    """
    Performs greedy range query to find best products within price range
    Uses AVL tree for efficient range filtering
    
    Parameters:
        products: List of all products
        min_price: Minimum price filter
        max_price: Maximum price filter
        max_results: Maximum number of results to return
    
    Returns:
        top_products: List of top products in range
        total_count: Total products in range
    """
    root = None
    for product in products:
        if product.price != "N/A":
            root = insert_avl(root, product)

    if not root:
        return [], 0

    range_products = []
    range_query_avl(root, min_price, max_price, range_products)
    if not range_products:
        return [], 0

    scores = [compute_rating_price_score(p) for p in range_products]

    indexed_products = [(scores[i], i, range_products[i]) for i in range(len(range_products))]
    indexed_products.sort(reverse=True)
    
    top_products = []
    for score, _, product in indexed_products[:min(max_results, len(range_products))]:
        product.score = score
        top_products.append(product)

    return top_products, len(range_products)


def impute_na_ratings(products):
    """
    Imputes missing ratings with average rating
    
    Returns:
        na_count: Number of ratings imputed
        avg_rating: Average rating used for imputation
    """
    valid_ratings = [parse_rating(p.rating) for p in products if parse_rating(p.rating) > 0]
    avg_rating = sum(valid_ratings) / len(valid_ratings) if valid_ratings else 4.0
    na_count = sum(1 for p in products if parse_rating(p.rating) == 0)

    for product in products:
        if parse_rating(product.rating) == 0:
            product.rating = f"{avg_rating:.1f}"

    return na_count, avg_rating