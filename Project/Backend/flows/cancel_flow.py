from services import order_service
from .track_flow import extract_idx, format_list

def handle_cancel(text, memory, current_user):
    if memory.get("awaiting_cancel_choice"):
        if text.lower() == "yes":
            memory.update({"awaiting_cancel_choice": False, "awaiting_cancel_order": True})
            return "Please provide the Order ID"
        elif text.lower() == "no":
            recent = order_service.get_recent_orders_df(current_user)
            if recent is None: return "You have no recent orders."
            memory.update({"recent_orders": recent, "awaiting_cancel_choice": False, "awaiting_cancel_selection": True})
            return format_list(recent, "cancel")

    if memory.get("awaiting_cancel_order"):
        order_ids = order_service.extract_order_ids(text)
        if order_ids:
            memory.update({"pending_cancel_order": order_ids, "awaiting_cancel_order": False, "awaiting_cancel_reason": True})
            return "Please provide reason for cancellation"
        return "Please provide a valid Order ID"

    if memory.get("awaiting_cancel_selection"):
        idx = extract_idx(text, memory.get("recent_orders"))
        if idx is None: return "Invalid selection."
        order_id = memory["recent_orders"].iloc[idx]["order_id"]
        memory.update({"pending_cancel_order": [order_id], "awaiting_cancel_selection": False, "awaiting_cancel_reason": True})
        return "Please provide reason for cancellation"

    if memory.get("awaiting_cancel_reason"):
        reason, ids = text, memory["pending_cancel_order"]
        memory["awaiting_cancel_reason"] = False
        return order_service.cancel_orders_by_ids(current_user, ids, reason)

    return None