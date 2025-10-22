"""
Heap-Based Sorting Functions
Efficient sorting algorithms using Python's heapq module
"""

import heapq
import re


def parse_discount(discount):
    """Extracts numeric discount value from discount string"""
    if discount == "N/A":
        return 0
    try:
        return int(re.sub(r"[^\d]", "", discount))
    except ValueError:
        return 0


def parse_rating(rating):
    """Converts rating string to float value"""
    if rating == "N/A":
        return 0.0
    try:
        return float(rating)
    except ValueError:
        return 0.0


def sort_by_discount(products, max_results=10):
    """
    Sorts products by discount in descending order using max heap
    Returns top N products
    """
    heap = []
    for i, product in enumerate(products):
        if product.price != "N/A":
            discount = parse_discount(product.discount)
            heapq.heappush(heap, (-discount, i, product))
    
    top_products = []
    for _ in range(min(max_results, len(heap))):
        if heap:
            top_products.append(heapq.heappop(heap)[2])
    return top_products


def sort_by_price_asc(products, max_results=10):
    """
    Sorts products by price in ascending order using min heap
    Returns top N products
    """
    heap = []
    valid_count = 0
    for i, product in enumerate(products):
        if product.price != "N/A":
            heapq.heappush(heap, (product.price, i, product))
            valid_count += 1
    
    top_products = []
    for _ in range(min(max_results, valid_count)):
        if heap:
            top_products.append(heapq.heappop(heap)[2])
    return top_products


def sort_by_price_desc(products, max_results=10):
    """
    Sorts products by price in descending order using max heap
    Returns top N products
    """
    heap = []
    valid_count = 0
    for i, product in enumerate(products):
        if product.price != "N/A":
            heapq.heappush(heap, (-product.price, i, product))
            valid_count += 1
    
    top_products = []
    for _ in range(min(max_results, valid_count)):
        if heap:
            top_products.append(heapq.heappop(heap)[2])
    return top_products


def sort_by_rating(products, max_results=10):
    """
    Sorts products by rating in descending order using max heap
    Returns top N products
    """
    heap = []
    for i, product in enumerate(products):
        if product.price != "N/A":
            rating = parse_rating(product.rating)
            heapq.heappush(heap, (-rating, i, product))
    
    top_products = []
    for _ in range(min(max_results, len(heap))):
        if heap:
            top_products.append(heapq.heappop(heap)[2])
    return top_products