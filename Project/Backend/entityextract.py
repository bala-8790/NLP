# =========================================
# ENTITY EXTRACTOR (Intent-Based NER)
# =========================================

import re


def extract_entities(text, intent):
    """
    Extract entities based on intent
    Returns: dict of slots
    """

    text = text.lower()
    entities = {}

    # =========================
    # ORDER ID
    # =========================
    if intent in ["track_order", "cancel_order", "refund_order", "return_order"]:
        numbers = re.findall(r'\d+', text)
        if numbers:
            entities["order_id"] = f"O{int(numbers[0]):08d}"

    # =========================
    # PRODUCT INDEX
    # =========================
    if intent in [
        "product_details",
        "product_price",
        "buy_products",
        "compare_product"
    ]:
        numbers = re.findall(r'\d+', text)

        if len(numbers) == 1:
            entities["product_index"] = int(numbers[0]) - 1

        elif len(numbers) >= 2:
            entities["product_index_1"] = int(numbers[0]) - 1
            entities["product_index_2"] = int(numbers[1]) - 1

    # =========================
    # QUANTITY
    # =========================
    if intent == "buy_products":
        numbers = re.findall(r'\d+', text)
        if numbers:
            entities["quantity"] = int(numbers[-1])

    # =========================
    # REASON (fallback)
    # =========================
    if intent in ["cancel_order", "return_order"]:
        if len(text.split()) > 3:
            entities["reason"] = text

    # =========================
    # SPECIAL KEYWORDS
    # =========================
    if "last order" in text:
        entities["reference"] = "last_order"

    if "recent" in text:
        entities["reference"] = "recent"

    return entities