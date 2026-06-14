# =========================================
# DIALOGUE MANAGER (Interactive + Slot Based)
# =========================================

import random
from entity_extractor import extract_entities


# =========================
# RESPONSE TEMPLATES
# =========================

RESPONSES = {

    "greeting": [
        "Hey there 👋 How can I help you today?",
        "Hello 😊 What would you like to do today?",
        "Hi! Need help with orders, products, or something else?"
    ],

    "ask_order_id": [
        "Could you share your order ID please? 📦",
        "I’ll need your order ID to check that.",
        "Please tell me your order ID 😊"
    ],

    "ask_cancel_reason": [
        "Got it 👍 Why would you like to cancel it?",
        "May I know the reason for cancellation?",
        "Please tell me the reason so I can proceed."
    ],

    "ask_quantity": [
        "How many units would you like?",
        "Please tell me the quantity 😊",
        "How many should I order for you?"
    ],

    "fallback": [
        "Hmm 🤔 I didn’t quite get that. Could you rephrase?",
        "Sorry, I didn’t understand that. Can you try again?",
        "I’m not sure I got that — can you clarify?"
    ]
}


def pick_response(key):
    return random.choice(RESPONSES.get(key, RESPONSES["fallback"]))


def add_suggestions(text, suggestions):
    msg = text + "\n\n👉 You can try:\n"
    for s in suggestions:
        msg += f"• {s}\n"
    return msg


# =========================
# MAIN DIALOGUE MANAGER
# =========================

def handle_dialogue(
    text,
    intent,
    memory,
    functions   # pass external functions from chatbot.py
):
    """
    memory → conversation_memory[user]
    functions → dict of business functions
    """

    # =========================
    # STEP 1: ENTITY EXTRACTION
    # =========================

    entities = extract_entities(text, intent)

    # Initialize slots if not exists
    if "slots" not in memory:
        memory["slots"] = {}

    # Fill slots
    for k, v in entities.items():
        memory["slots"][k] = v

    slots = memory["slots"]

    # =========================
    # GREETING
    # =========================

    if intent == "greeting":
        return pick_response("greeting")

    # =========================
    # TRACK ORDER
    # =========================

    if intent == "track_order":

        if not slots.get("order_id"):
            return add_suggestions(
                pick_response("ask_order_id"),
                ["Track order O00000012", "Check my last order"]
            )

        status = functions["get_order_status"](slots["order_id"])

        if status:
            eta = functions["get_delivery_eta"](slots["order_id"])

            return f"""
📦 Order Details

Order ID: {slots['order_id']}
Status: {status}
{eta}

Anything else I can help you with? 😊
"""
        return "❌ Order not found"

    # =========================
    # CANCEL ORDER
    # =========================

    if intent == "cancel_order":

        if not slots.get("order_id"):
            return add_suggestions(
                "Which order would you like to cancel?",
                ["Cancel order O00000012", "Cancel my last order"]
            )

        if not slots.get("reason"):
            return pick_response("ask_cancel_reason")

        result = functions["cancel_order"](
            [slots["order_id"]],
            slots["reason"]
        )

        memory["slots"] = {}  # reset after completion

        return result + "\n\nLet me know if you need anything else 👍"

    # =========================
    # BUY PRODUCT
    # =========================

    if intent == "buy_products":

        products = memory.get("last_products")

        if products is None:
            return "Please search for a product first 🔍"

        if slots.get("product_index") is None:
            return add_suggestions(
                "Which product would you like to buy?",
                ["Buy 1", "Purchase product 2"]
            )

        if slots.get("quantity") is None:
            return add_suggestions(
                pick_response("ask_quantity"),
                ["1", "2", "3"]
            )

        product = products.iloc[slots["product_index"]]

        order_id = functions["place_order"](
            product,
            slots["quantity"]
        )

        memory["slots"] = {}

        return f"""
🎉 Order placed successfully!

📦 Order ID: {order_id}
Product: {product['product_name']}
Quantity: {slots['quantity']}

Need anything else? 😊
"""

    # =========================
    # PRODUCT DETAILS
    # =========================

    if intent == "product_details":

        products = memory.get("last_products")

        if products is None:
            return "Please search for a product first"

        if slots.get("product_index") is None:
            return "Which product do you want details for?"

        p = products.iloc[slots["product_index"]]

        return f"""
📦 Product Details

Name: {p['product_name']}
Brand: {p['brand']}
Category: {p['category']}
Price: ₹{p['price']}
Rating: ⭐{p['rating']}
"""

    # =========================
    # COMPARE PRODUCTS
    # =========================

    if intent == "compare_product":

        products = memory.get("last_products")

        if products is None:
            return "Please search for products first"

        if not slots.get("product_index_1") or not slots.get("product_index_2"):
            return "Please provide two product numbers (e.g., compare 1 2)"

        p1 = products.iloc[slots["product_index_1"]]
        p2 = products.iloc[slots["product_index_2"]]

        return f"""
📊 Product Comparison

{p1['product_name']} vs {p2['product_name']}

Price: ₹{p1['price']} | ₹{p2['price']}
Rating: ⭐{p1['rating']} | ⭐{p2['rating']}
"""

    # =========================
    # FALLBACK
    # =========================

    return pick_response("fallback")