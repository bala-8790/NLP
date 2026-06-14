import re
from services import order_service

def handle_buy(text, memory, current_user):
    """Handles the quantity collection step of the buying process."""
    if memory.get("awaiting_quantity"):
        nums = re.findall(r'\d+', text)
        if nums:
            qty = int(nums[0])
            product = memory.get("pending_product")
            
            # Reset state
            memory["awaiting_quantity"] = False
            memory["pending_product"] = None
            
            # Place Order
            order_id = order_service.place_new_order(
                current_user, 
                product["product_id"], 
                qty
            )
            
            return (
                f"✅ **Order Successful!**\n"
                f"Order ID: {order_id}\n"
                f"Product: {product['product_name']}\n"
                f"Quantity: {qty}\n\n"
                f"Thank you for shopping! 🛍️"
            )
        
        return "Please provide a valid quantity (number) to complete your purchase."
    
    return None