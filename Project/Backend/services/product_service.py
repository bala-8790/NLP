import pandas as pd
from difflib import get_close_matches
from rag.rag_retriever import retrieve_product_with_score

# =========================
# CONFIG & PATHS
# =========================
BASE_PATH = "F:/personal/project/Project/Data sets/ecommerce_dataset/"
PRODUCTS_PATH = BASE_PATH + "products.csv"

def load_products():
    """Loads the product dataset from CSV."""
    return pd.read_csv(PRODUCTS_PATH)

# =========================
# SEARCH & CORRECTION
# =========================

def correct_query(query):
    """Corrects typos in the search query based on product names and categories."""
    products = load_products()
    
    # Create a list of possible matches from names and categories
    words = products["product_name"].str.lower().tolist()
    words += products["category"].str.lower().tolist()
    
    match = get_close_matches(query.lower(), words, n=1, cutoff=0.7)
    return match[0] if match else query

def search_products(query):
    """
    Searches products using RAG retriever and applies typo correction.
    Returns a sorted DataFrame.
    """
    corrected_query = correct_query(query)
    results = retrieve_product_with_score(corrected_query, top_k=5)

    if results:
        df = pd.DataFrame([r["product"] for r in results])
        # Rank by rating for better user experience
        df = df.sort_values("rating", ascending=False)
        return df.reset_index(drop=True)
    
    return pd.DataFrame()

# =========================
# RECOMMENDATIONS
# =========================

def get_recommendations_by_ids(product_ids, limit=5):
    """
    Given a list of product IDs (from order history), 
    returns a random sample of those products.
    """
    products = load_products()
    rec = products[products["product_id"].isin(product_ids)]
    
    if rec.empty:
        return pd.DataFrame()
        
    return rec.sample(min(limit, len(rec))).reset_index(drop=True)

# =========================
# FORMATTING
# =========================

def format_product_list(results):
    """Converts a DataFrame of products into a user-friendly string."""
    if results.empty:
        return "I couldn't find any products matching your request."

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

def format_single_product_details(product_row):
    """Formats the detailed view of a single product."""
    return f"""
📦 Product Details

Name: {product_row['product_name']}
Brand: {product_row['brand']}
Category: {product_row['category']}
Price: ₹{product_row['price']}
Rating: ⭐{product_row['rating']}
"""