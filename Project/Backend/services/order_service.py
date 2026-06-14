import pandas as pd
import re

# =========================
# CONFIG & PATHS
# =========================
BASE_PATH = "F:/personal/project/Project/Data sets/ecommerce_dataset/"
ORDER_ITEMS_PATH = BASE_PATH + "order_items.csv"

def load_orders():
    """Loads the order history from CSV."""
    return pd.read_csv(ORDER_ITEMS_PATH)

# =========================
# READ OPERATIONS
# =========================

def get_user_orders(user_id):
    """Returns a formatted string of all orders for a specific user."""
    orders = load_orders()
    user_orders = orders[orders["user_id"] == str(user_id)]

    if user_orders.empty:
        return "You have no orders yet."

    response = "📦 Your Orders:\n\n"
    for _, row in user_orders.iterrows():
        qty = int(row.get("quantity", 1)) if pd.notna(row.get("quantity")) else 1
        response += f"{row['order_id']} | Product {row['product_id']} | Qty: {qty}\n"
    return response

def get_recent_orders_df(user_id, limit=5, delivered_only=False):
    """
    Returns a DataFrame of recent orders for selection menus.
    Can filter by status if your CSV supports a 'status' column.
    """
    orders = load_orders()
    user_orders = orders[orders["user_id"] == str(user_id)]

    if user_orders.empty:
        return None

    # If you eventually add a status column, you can filter here:
    # if delivered_only:
    #     user_orders = user_orders[user_orders["status"] == "Delivered"]

    return user_orders.tail(limit).reset_index(drop=True)

def get_order_details(order_id, user_id):
    """Retrieves status and ETA for a specific order."""
    orders = load_orders()
    result = orders[
        (orders["order_id"] == order_id) & 
        (orders["user_id"] == str(user_id))
    ]

    if result.empty:
        return None

    return {
        "status": "Processing",
        "eta": "Expected delivery in 3-5 days 🚚"
    }

# =========================
# WRITE OPERATIONS
# =========================

def place_new_order(user_id, product_id, quantity):
    """Creates a new order entry and saves to CSV."""
    orders = load_orders()
    
    # Generate ID based on current count
    new_id = f"O{len(orders) + 1:08d}"
    
    new_row = {
        "order_id": new_id,
        "product_id": product_id,
        "user_id": str(user_id),
        "quantity": quantity
    }

    orders = pd.concat([orders, pd.DataFrame([new_row])], ignore_index=True)
    orders.to_csv(ORDER_ITEMS_PATH, index=False)
    return new_id

def cancel_orders_by_ids(user_id, order_ids, reason):
    """Removes orders from the CSV and returns a status message."""
    orders = load_orders()
    cancelled = []
    user_id_str = str(user_id)

    for oid in order_ids:
        mask = (orders["order_id"] == oid) & (orders["user_id"] == user_id_str)
        if not orders[mask].empty:
            orders = orders[~mask]
            cancelled.append(oid)

    if cancelled:
        orders.to_csv(ORDER_ITEMS_PATH, index=False)
        return f"❌ Cancelled orders: {', '.join(cancelled)}\nReason: {reason}"
    
    return "I couldn't find those orders in your history."

# =========================
# UTILITIES
# =========================

def extract_order_ids(text):
    """Regex helper to find order numbers in user input."""
    numbers = re.findall(r'\d+', text)
    if not numbers:
        return []
    return [f"O{int(n):08d}" for n in numbers]