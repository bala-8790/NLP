import pandas as pd
import csv
import uuid
import re
from difflib import get_close_matches

from intent_model.bert_intent_predict import predict_intent
from rag.rag_retriever import retrieve_product_with_score


# =========================
# CONFIG
# =========================

CONFIDENCE_THRESHOLD = 0.30

BASE_PATH = "F:/personal/project/Project/Data sets/ecommerce_dataset/"

PRODUCTS_PATH = BASE_PATH + "products.csv"
ORDER_ITEMS_PATH = BASE_PATH + "order_items.csv"
CHAT_LOG_PATH = BASE_PATH + "chat_logs.csv"

current_user = None
current_conversation_id = None

conversation_memory = {}


# =========================
# USER SESSION
# =========================

def set_current_user(user_id):

    global current_user
    current_user = str(user_id)

    if current_user not in conversation_memory:

        conversation_memory[current_user] = {

            "last_products": None,

            "awaiting_order_id": False,

            "awaiting_refund_order": False,

            "awaiting_cancel_order": False,

            "awaiting_cancel_reason": False,

            "pending_cancel_order": None,

            "awaiting_quantity": False,

            "pending_product": None,

            # 🔥 EXISTING
            "awaiting_reorder_selection": False,
            "recent_orders": None,

            # 🔥 NEW RETURN FLOW
            "awaiting_return_selection": False,
            "awaiting_return_reason": False,
            "recent_delivered_orders": None,
            "pending_return_order": None,

            # 🔥 NEW TRACK/CANCEL FLOW
            "awaiting_track_choice": False,
            "awaiting_track_selection": False,
            "awaiting_cancel_choice": False,
            "awaiting_cancel_selection": False
        }


# =========================
# SAVE CHAT
# =========================

def save_chat(user_id, message, reply):

    global current_conversation_id

    if current_conversation_id is None:
        current_conversation_id = str(uuid.uuid4())

    with open(CHAT_LOG_PATH, "a", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow([
            user_id,
            current_conversation_id,
            message,
            reply
        ])


# =========================
# LOAD DATA
# =========================

def load_products():
    return pd.read_csv(PRODUCTS_PATH)

def load_orders():
    return pd.read_csv(ORDER_ITEMS_PATH)


# =========================
# TYPO CORRECTION
# =========================

def correct_query(query):

    products = load_products()

    words = products["product_name"].str.lower().tolist()
    words += products["category"].str.lower().tolist()

    match = get_close_matches(query, words, n=1, cutoff=0.7)

    if match:
        return match[0]

    return query


# =========================
# ORDER ID EXTRACTION
# =========================

def extract_order_ids(text):

    numbers = re.findall(r'\d+', text)

    if not numbers:
        return []

    return [f"O{int(n):08d}" for n in numbers]


# =========================
# ORDER STATUS
# =========================

def get_order_status(order_id):

    orders = load_orders()

    result = orders[
        (orders["order_id"] == order_id) &
        (orders["user_id"] == current_user)
    ]

    if result.empty:
        return None

    return "Processing"


# =========================
# DELIVERY ETA
# =========================

def get_delivery_eta(order_id):

    orders = load_orders()

    result = orders[
        (orders["order_id"] == order_id) &
        (orders["user_id"] == current_user)
    ]

    if result.empty:
        return None

    return "Expected delivery in 3-5 days 🚚"


# =========================
# ORDER HISTORY
# =========================

def get_user_orders():

    orders = load_orders()

    user_orders = orders[orders["user_id"] == current_user]

    if user_orders.empty:
        return "You have no orders yet."

    response = "📦 Your Orders:\n\n"

    for _, row in user_orders.iterrows():

        qty = row.get("quantity", 1)

        if pd.isna(qty):
            qty = 1

        qty = int(qty)

        response += f"{row['order_id']} | Product {row['product_id']} | Qty: {qty}\n"

    return response


# =========================
# 🔥 NEW FUNCTION
# =========================

def get_recent_orders():

    orders = load_orders()

    user_orders = orders[orders["user_id"] == current_user]

    if user_orders.empty:
        return None

    recent = user_orders.tail(5).reset_index(drop=True)

    return recent


# =========================
# 🔥 NEW FUNCTION (DELIVERED ORDERS)
# =========================

def get_delivered_orders():

    orders = load_orders()

    user_orders = orders[orders["user_id"] == current_user]

    if user_orders.empty:
        return None

    delivered = user_orders.tail(5).reset_index(drop=True)

    return delivered


# =========================
# PLACE ORDER
# =========================

def place_order(product, quantity):

    orders = load_orders()

    new_id = f"O{len(orders) + 1:08d}"

    new_row = {
        "order_id": new_id,
        "product_id": product["product_id"],
        "user_id": current_user,
        "quantity": quantity
    }

    orders = pd.concat([orders, pd.DataFrame([new_row])])

    orders.to_csv(ORDER_ITEMS_PATH, index=False)

    return new_id


# =========================
# CANCEL ORDER
# =========================

def cancel_order(order_ids, reason):

    orders = load_orders()

    cancelled = []

    for oid in order_ids:

        mask = (
            (orders["order_id"] == oid) &
            (orders["user_id"] == current_user)
        )

        if not orders[mask].empty:
            orders = orders[~mask]
            cancelled.append(oid)

    orders.to_csv(ORDER_ITEMS_PATH, index=False)

    if cancelled:
        return f"❌ Cancelled orders: {', '.join(cancelled)}\nReason: {reason}"

    return "I couldn't find those orders."


# =========================
# REFUND
# =========================

def refund_order(order_id):

    orders = load_orders()

    result = orders[
        (orders["order_id"] == order_id) &
        (orders["user_id"] == current_user)
    ]

    if result.empty:
        return "Order not found"

    return f"💰 Refund request created for order {order_id}. Amount will be credited in 5-7 days."


# =========================
# REORDER
# =========================

def reorder(order_id):

    orders = load_orders()

    result = orders[
        (orders["order_id"] == order_id) &
        (orders["user_id"] == current_user)
    ]

    if result.empty:
        return "Order not found"

    product_id = result.iloc[0]["product_id"]
    qty = int(result.iloc[0]["quantity"])

    products = load_products()

    product = products[products["product_id"] == product_id].iloc[0]

    new_order = place_order(product, qty)

    return f"🔁 Reorder successful\nNew Order ID: {new_order}"


# =========================
# RECOMMEND PRODUCTS
# =========================

def recommend_from_orders():

    orders = load_orders()

    user_orders = orders[orders["user_id"] == current_user]

    if user_orders.empty:
        return "No previous orders for recommendations"

    product_ids = user_orders["product_id"].unique()

    products = load_products()

    rec = products[products["product_id"].isin(product_ids)]

    rec = rec.sample(min(5, len(rec)))

    return show_products(rec.reset_index(drop=True))


# =========================
# PRODUCT SEARCH
# =========================

def search_products(query):

    query = correct_query(query)

    results = retrieve_product_with_score(query, top_k=5)

    if results:

        df = pd.DataFrame([r["product"] for r in results])

        df = df.sort_values("rating", ascending=False)

        return df.reset_index(drop=True)

    return pd.DataFrame()


# =========================
# SHOW PRODUCTS
# =========================

def show_products(results):

    response = "Here are some products you might like:\n\n"

    for i, row in results.iterrows():

        response += (
            f"{i+1}. {row['product_name']} "
            f"(Brand: {row['brand']}) "
            f"– ₹{row['price']} ⭐{row['rating']}\n"
        )

    response += "\nYou can ask:\n"
    response += "• details 1\n"
    response += "• price 2\n"
    response += "• buy 1\n"
    response += "• compare 1 2\n"

    return response


# =========================
# MAIN RESPONSE (INTENT BASED)
# =========================

def get_response(text):

    memory = conversation_memory[current_user]

    # =====================
    # 🔥 NEW TRACK FLOW
    # =====================

    if memory.get("awaiting_track_choice"):

        if text.lower() == "yes":
            memory["awaiting_track_choice"] = False
            memory["awaiting_order_id"] = True
            return "Please provide your Order ID"

        elif text.lower() == "no":
            recent = get_recent_orders()

            if recent is None:
                return "You have no recent orders."

            memory["recent_orders"] = recent
            memory["awaiting_track_choice"] = False
            memory["awaiting_track_selection"] = True

            response = "📦 Your Recent Orders:\n\n"

            for i, row in recent.iterrows():
                response += f"{i+1}. {row['order_id']} | Product {row['product_id']}\n"

            response += "\n👉 Reply like: track 1"
            return response

    if memory.get("awaiting_track_selection"):

        numbers = re.findall(r'\d+', text)

        if not numbers:
            return "Please select a valid option (e.g., track 1)"

        idx = int(numbers[0]) - 1
        recent = memory["recent_orders"]

        if idx < 0 or idx >= len(recent):
            return "Invalid selection"

        order_id = recent.iloc[idx]["order_id"]

        memory["awaiting_track_selection"] = False

        status = get_order_status(order_id)

        if status:
            eta = get_delivery_eta(order_id)
            return f"\n📦 Order ID: {order_id}\nStatus: {status}\n{eta}"

        return "Order not found"


    # =====================
    # 🔥 NEW CANCEL FLOW
    # =====================

    if memory.get("awaiting_cancel_choice"):

        if text.lower() == "yes":
            memory["awaiting_cancel_choice"] = False
            memory["awaiting_cancel_order"] = True
            return "Please provide the order ID"

        elif text.lower() == "no":
            recent = get_recent_orders()

            if recent is None:
                return "You have no recent orders."

            memory["recent_orders"] = recent
            memory["awaiting_cancel_choice"] = False
            memory["awaiting_cancel_selection"] = True

            response = "📦 Your Recent Orders:\n\n"

            for i, row in recent.iterrows():
                response += f"{i+1}. {row['order_id']} | Product {row['product_id']}\n"

            response += "\n👉 Reply like: cancel 1"
            return response

    if memory.get("awaiting_cancel_selection"):

        numbers = re.findall(r'\d+', text)

        if not numbers:
            return "Please select a valid option (e.g., cancel 1)"

        idx = int(numbers[0]) - 1
        recent = memory["recent_orders"]

        if idx < 0 or idx >= len(recent):
            return "Invalid selection"

        order_id = recent.iloc[idx]["order_id"]

        memory["pending_cancel_order"] = [order_id]
        memory["awaiting_cancel_selection"] = False
        memory["awaiting_cancel_reason"] = True

        return "Please provide reason for cancellation"


    # =====================
    # EXISTING LOGIC (UNCHANGED BELOW)
    # =====================

    if memory.get("awaiting_return_selection"):

        numbers = re.findall(r'\d+', text)

        if not numbers:
            return "Please select a valid order number (e.g., return 1)"

        idx = int(numbers[0]) - 1
        recent = memory["recent_delivered_orders"]

        if idx < 0 or idx >= len(recent):
            return "Invalid selection"

        order_id = recent.iloc[idx]["order_id"]

        memory["pending_return_order"] = order_id
        memory["awaiting_return_selection"] = False
        memory["awaiting_return_reason"] = True

        return "Please tell the reason for return"


    if memory.get("awaiting_return_reason"):

        reason = text
        order_id = memory["pending_return_order"]

        memory["awaiting_return_reason"] = False

        return f"✅ Return initiated for order {order_id}\nReason: {reason}"


    if memory.get("awaiting_reorder_selection"):

        numbers = re.findall(r'\d+', text)

        if not numbers:
            return "Please select a valid order number (e.g., repeat 1)"

        idx = int(numbers[0]) - 1

        recent = memory["recent_orders"]

        if idx < 0 or idx >= len(recent):
            return "Invalid selection"

        order_id = recent.iloc[idx]["order_id"]

        memory["awaiting_reorder_selection"] = False

        return reorder(order_id)


    if memory["awaiting_order_id"]:

        order_ids = extract_order_ids(text)

        if order_ids:
            memory["awaiting_order_id"] = False

            status = get_order_status(order_ids[0])

            if status:
                eta = get_delivery_eta(order_ids[0])

                return f"""
📦 Order ID: {order_ids[0]}
Status: {status}
{eta}
"""
            return "Order not found"

        return "Please provide a valid order ID"


    if memory["awaiting_cancel_order"]:

        order_ids = extract_order_ids(text)

        if order_ids:
            memory["pending_cancel_order"] = order_ids
            memory["awaiting_cancel_order"] = False
            memory["awaiting_cancel_reason"] = True

            return "Please provide reason for cancellation"

        return "Please provide a valid order ID"


    if memory["awaiting_cancel_reason"]:

        reason = text
        order_ids = memory["pending_cancel_order"]

        memory["awaiting_cancel_reason"] = False

        return cancel_order(order_ids, reason)


    if memory["awaiting_quantity"]:

        qty = int(re.findall(r'\d+', text)[0])
        product = memory["pending_product"]

        memory["awaiting_quantity"] = False

        order_id = place_order(product, qty)

        return f"✅ Order placed\nOrder ID: {order_id}\nQuantity: {qty}"


    intent, conf, _ = predict_intent(text)

    if conf < CONFIDENCE_THRESHOLD:
        return "🤖 I couldn't understand that clearly."


    if intent == "greeting":
        return "Hello 👋 How can I assist you today?"


    if intent == "know_orders":
        return get_user_orders()


    if intent == "track_order":

        order_ids = extract_order_ids(text)

        if order_ids:
            status = get_order_status(order_ids[0])

            if status:
                eta = get_delivery_eta(order_ids[0])

                return f"""
📦 Order ID: {order_ids[0]}
Status: {status}
{eta}
"""
            return "Order not found"

        memory["awaiting_track_choice"] = True
        return "Do you know the Order ID you want to track? (yes/no)"


    if intent == "cancel_order":

        order_ids = extract_order_ids(text)

        if order_ids:
            memory["pending_cancel_order"] = order_ids
            memory["awaiting_cancel_reason"] = True

            return "Please provide reason for cancellation"

        memory["awaiting_cancel_choice"] = True
        return "Do you know the Order ID you want to cancel? (yes/no)"


    if intent == "return_orders":

        delivered = get_delivered_orders()

        if delivered is None:
            return "You have no delivered orders to return."

        memory["recent_delivered_orders"] = delivered
        memory["awaiting_return_selection"] = True

        response = "📦 Delivered Orders:\n\n"

        for i, row in delivered.iterrows():
            response += f"{i+1}. {row['order_id']} | Product {row['product_id']}\n"

        response += "\n👉 Reply like: return 1"

        return response


    if intent == "order_again":

        recent = get_recent_orders()

        if recent is None:
            return "You have no previous orders."

        memory["recent_orders"] = recent
        memory["awaiting_reorder_selection"] = True

        response = "📦 Your Recent Orders:\n\n"

        for i, row in recent.iterrows():
            response += f"{i+1}. {row['order_id']} | Product {row['product_id']}\n"

        response += "\n👉 Reply like: repeat 1"

        return response


    if intent == "product_recommendation":
        return recommend_from_orders()


    products = memory.get("last_products")

    if products is not None and not products.empty:

        numbers = re.findall(r'\d+', text)

        if intent == "product_details" and numbers:
            p = products.iloc[int(numbers[0]) - 1]

            return f"""
📦 Product Details

Name: {p['product_name']}
Brand: {p['brand']}
Category: {p['category']}
Price: ₹{p['price']}
Rating: ⭐{p['rating']}
"""


        if intent == "product_price" and numbers:
            p = products.iloc[int(numbers[0]) - 1]
            return f"💰 Price of {p['product_name']} is ₹{p['price']}"


        if intent == "buy_products" and numbers:

            product = products.iloc[int(numbers[0]) - 1]

            memory["pending_product"] = product
            memory["awaiting_quantity"] = True

            return "How many quantity would you like?"


        if intent == "compare_product" and len(numbers) >= 2:

            p1 = products.iloc[int(numbers[0]) - 1]
            p2 = products.iloc[int(numbers[1]) - 1]

            return f"""
📊 Product Comparison

{p1['product_name']} vs {p2['product_name']}

Price: ₹{p1['price']} | ₹{p2['price']}
Rating: ⭐{p1['rating']} | ⭐{p2['rating']}
"""


    if intent in ["product_search", "browse_product", "find_product"]:

        results = search_products(text)

        if not results.empty:
            memory["last_products"] = results
            return show_products(results)

        return "I couldn't find products matching your request."


    return "🤖 I couldn't understand that."