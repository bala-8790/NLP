import uuid

def initialize_user_memory(user_id, conversation_memory):
    """Sets up the state machine for a new user session."""
    user_id = str(user_id)
    if user_id not in conversation_memory:
        conversation_memory[user_id] = {
            "last_products": None,
            "pending_product": None,
            "awaiting_quantity": False,
            
            # Tracking & Order flows
            "awaiting_order_id": False,
            "awaiting_track_choice": False,
            "awaiting_track_selection": False,
            "recent_orders": None,

            # Cancel flows
            "awaiting_cancel_choice": False,
            "awaiting_cancel_order": False,
            "awaiting_cancel_selection": False,
            "awaiting_cancel_reason": False,
            "pending_cancel_order": None,

            # Return flows
            "awaiting_return_selection": False,
            "awaiting_return_reason": False,
            "recent_delivered_orders": None,
            "pending_return_order": None,

            # Reorder flow
            "awaiting_reorder_selection": False
        }
    return conversation_memory[user_id]

def generate_conversation_id():
    """Generates a unique ID for a chat session."""
    return str(uuid.uuid4())