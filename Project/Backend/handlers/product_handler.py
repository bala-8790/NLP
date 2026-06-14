import re
from services import product_service
from services import order_service

def handle_product_intents(text, intent, memory, current_user):
    """
    Routes product-related intents (search, details, price, compare, buy).
    Returns a response string if handled, else None.
    """
    
    # 1. HANDLE SEARCH/BROWSE
    if intent in ["product_search", "browse_product", "find_product"]:
        results = product_service.search_products(text)
        if not results.empty:
            memory["last_products"] = results
            return product_service.format_product_list(results)
        return "I couldn't find any products matching your request."

    # 2. HANDLE RECOMMENDATIONS
    if intent == "product_recommendation":
        # Get user history to find relevant items
        orders = order_service.load_orders()
        user_p_ids = orders[orders["user_id"] == str(current_user)]["product_id"].unique()
        
        if len(user_p_ids) == 0:
            return "You haven't ordered anything yet! Here are some of our top products instead."
        
        rec_df = product_service.get_recommendations_by_ids(user_p_ids)
        memory["last_products"] = rec_df
        return product_service.format_product_list(rec_df)

    # 3. CONTEXTUAL ACTIONS (Details, Price, Buy, Compare)
    # These require 'last_products' to be in memory from a previous search
    last_p = memory.get("last_products")
    if last_p is not None and not last_p.empty:
        numbers = re.findall(r'\d+', text)
        
        if numbers:
            # Handle single product actions (Details, Price, Buy)
            idx = int(numbers[0]) - 1
            if 0 <= idx < len(last_p):
                selected = last_p.iloc[idx]
                
                if intent == "product_details":
                    return product_service.format_single_product_details(selected)
                
                if intent == "product_price":
                    return f"💰 The price of {selected['product_name']} is ₹{selected['price']}."
                
                if intent == "buy_products":
                    memory.update({
                        "pending_product": selected,
                        "awaiting_quantity": True
                    })
                    return f"How many units of '{selected['product_name']}' would you like to order?"

            # Handle comparison (requires at least 2 numbers)
            if intent == "compare_product" and len(numbers) >= 2:
                idx1, idx2 = int(numbers[0]) - 1, int(numbers[1]) - 1
                if 0 <= idx1 < len(last_p) and 0 <= idx2 < len(last_p):
                    p1, p2 = last_p.iloc[idx1], last_p.iloc[idx2]
                    return format_comparison(p1, p2)

    return None

def format_comparison(p1, p2):
    """Helper to format a side-by-side comparison."""
    return f"""
📊 Product Comparison

{p1['product_name']}  VS  {p2['product_name']}
-------------------------------------------
Brand:   {p1['brand']} | {p2['brand']}
Price:   ₹{p1['price']} | ₹{p2['price']}
Rating:  ⭐{p1['rating']} | ⭐{p2['rating']}
Category:{p1['category']} | {p2['category']}
"""