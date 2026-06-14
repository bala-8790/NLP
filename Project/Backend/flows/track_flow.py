import re
from services import order_service

def handle_track(text, memory, current_user):
    # Step 1: User chose "Yes" (Knows ID) or "No" (See list)
    if memory.get("awaiting_track_choice"):
        if text.lower() == "yes":
            memory.update({"awaiting_track_choice": False, "awaiting_order_id": True})
            return "Please provide your Order ID"
        elif text.lower() == "no":
            recent = order_service.get_recent_orders_df(current_user)
            if recent is None: return "You have no recent orders."
            memory.update({"recent_orders": recent, "awaiting_track_choice": False, "awaiting_track_selection": True})
            return format_list(recent, "track")

    # Step 2: User selected from the list (e.g., "track 1")
    if memory.get("awaiting_track_selection"):
        idx = extract_idx(text, memory.get("recent_orders"))
        if idx is None: return "Invalid selection. Reply like: track 1"
        order_id = memory["recent_orders"].iloc[idx]["order_id"]
        memory["awaiting_track_selection"] = False
        return get_status_msg(order_id, current_user)

    # Step 3: User provided a direct Order ID
    if memory.get("awaiting_order_id"):
        order_ids = order_service.extract_order_ids(text)
        if order_ids:
            memory["awaiting_order_id"] = False
            return get_status_msg(order_ids[0], current_user)
        return "Please provide a valid Order ID."

    return None

def get_status_msg(order_id, user_id):
    details = order_service.get_order_details(order_id, user_id)
    if details:
        return f"\n📦 Order ID: {order_id}\nStatus: {details['status']}\n{details['eta']}"
    return "Order not found."

def extract_idx(text, df):
    nums = re.findall(r'\d+', text)
    if not nums or df is None: return None
    idx = int(nums[0]) - 1
    return idx if 0 <= idx < len(df) else None

def format_list(df, action):
    res = "📦 Recent Orders:\n\n"
    for i, row in df.iterrows():
        res += f"{i+1}. {row['order_id']} | Product {row['product_id']}\n"
    return res + f"\n👉 Reply like: {action} 1"