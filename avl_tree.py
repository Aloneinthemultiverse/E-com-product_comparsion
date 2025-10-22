"""
AVL Tree Implementation for Range Queries
Maintains balanced tree structure for efficient price range searches
"""

class AVLNode:
    def __init__(self, product):
        self.product = product
        self.left = None
        self.right = None
        self.height = 1


def get_height(node):
    """Returns the height of a node"""
    return node.height if node else 0


def update_height(node):
    """Updates the height of a node based on its children"""
    node.height = max(get_height(node.left), get_height(node.right)) + 1


def get_balance(node):
    """Calculates the balance factor of a node"""
    return get_height(node.left) - get_height(node.right) if node else 0


def left_rotate(y):
    """Performs left rotation on the given node"""
    x = y.right
    T2 = x.left
    x.left = y
    y.right = T2
    update_height(y)
    update_height(x)
    return x


def right_rotate(x):
    """Performs right rotation on the given node"""
    y = x.left
    T2 = y.right
    y.right = x
    x.left = T2
    update_height(x)
    update_height(y)
    return y


def insert_avl(root, product):
    """
    Inserts a product into the AVL tree based on price
    Returns the new root of the tree
    """
    if not root:
        return AVLNode(product)
    
    if product.price < root.product.price:
        root.left = insert_avl(root.left, product)
    elif product.price > root.product.price:
        root.right = insert_avl(root.right, product)
    else:
        return root  # No duplicates

    update_height(root)
    balance = get_balance(root)

    # Left Left Case
    if balance > 1 and product.price < root.left.product.price:
        return right_rotate(root)

    # Right Right Case
    if balance < -1 and product.price > root.right.product.price:
        return left_rotate(root)

    # Left Right Case
    if balance > 1 and product.price > root.left.product.price:
        root.left = left_rotate(root.left)
        return right_rotate(root)

    # Right Left Case
    if balance < -1 and product.price < root.right.product.price:
        root.right = right_rotate(root.right)
        return left_rotate(root)

    return root


def range_query_avl(node, min_price, max_price, results):
    """
    Performs range query on AVL tree to find products within price range
    Results are appended to the results list
    """
    if not node:
        return
    
    if min_price < node.product.price:
        range_query_avl(node.left, min_price, max_price, results)
    
    if min_price <= node.product.price <= max_price:
        results.append(node.product)
    
    if max_price > node.product.price:
        range_query_avl(node.right, min_price, max_price, results)