from services import order_service
from .track_flow import extract_idx

def handle_return(text, memory, current_user):
    if memory.get("awaiting_return_selection"):
        idx = extract_idx(text, memory.get("recent_delivered_orders"))
        if idx is None: return "Invalid selection. Reply like: return 1"
        
        memory.update({
            "pending_return_order": memory["recent_delivered_orders"].iloc[idx]["order_id"],
            "awaiting_return_selection": False, 
            "awaiting_return_reason": True
        })
        return "Please tell the reason for return"

    if memory.get("awaiting_return_reason"):
        reason, order_id = text, memory["pending_return_order"]
        memory["awaiting_return_reason"] = False
        return f"✅ Return initiated for order {order_id}\nReason: {reason}"
    
    return None