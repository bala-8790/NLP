import re
from difflib import get_close_matches
from services.product_service import load_products

def correct_query(query):

    products = load_products()

    words = products["product_name"].str.lower().tolist()
    words += products["category"].str.lower().tolist()

    match = get_close_matches(query, words, n=1, cutoff=0.7)

    return match[0] if match else query


def extract_order_ids(text):

    numbers = re.findall(r'\d+', text)

    if not numbers:
        return []

    return [f"O{int(n):08d}" for n in numbers]