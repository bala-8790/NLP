from services import order_service
from services import product_service
from .track_flow import extract_idx

def handle_reorder(text, memory, current_user):
    if memory.get("awaiting_reorder_selection"):
        idx = extract_idx(text, memory.get("recent_orders"))
        if idx is None: return "Invalid selection. Reply like: repeat 1"
        
        # Get details of the old order
        recent_df = memory["recent_orders"]
        old_order = recent_df.iloc[idx]
        
        # Create new order using same product and qty
        new_id = order_service.place_new_order(
            current_user, 
            old_order["product_id"], 
            old_order.get("quantity", 1)
        )
        
        memory["awaiting_reorder_selection"] = False
        return f"🔁 Reorder successful\nNew Order ID: {new_id}"
    
    return None