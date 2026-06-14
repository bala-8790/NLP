from intent_model.bert_intent_predict import predict_intent
from handlers import product_handler
from services import order_service
from flows import track_flow, cancel_flow, return_flow, reorder_flow, buy_flow

CONFIDENCE_THRESHOLD = 0.30


def handle_response(text, current_user, memory, role="user"):
    """
    text         = user message
    current_user = logged in user_id
    memory       = user conversation memory
    role         = user / admin

    Admin users can see terminal intent logs.
    Normal users cannot.
    """

    # ==================================================
    # 1. PRIORITY FLOWS (ongoing multi-step conversations)
    # ==================================================

    flow_response = (
        buy_flow.handle_buy(text, memory, current_user) or
        track_flow.handle_track(text, memory, current_user) or
        cancel_flow.handle_cancel(text, memory, current_user) or
        return_flow.handle_return(text, memory, current_user) or
        reorder_flow.handle_reorder(text, memory, current_user)
    )

    if flow_response:
        return flow_response

    # ==================================================
    # 2. INTENT PREDICTION
    # role passed so only admin sees terminal logs
    # ==================================================

    intent, conf, _ = predict_intent(text, role)

    if conf < CONFIDENCE_THRESHOLD:
        return "🤖 I'm not quite sure I understood. Could you rephrase that?"

    # ==================================================
    # 3. PRODUCT HANDLER
    # search / details / price / compare / buy selection
    # ==================================================

    prod_response = product_handler.handle_product_intents(
        text,
        intent,
        memory,
        current_user
    )

    if prod_response:
        return prod_response

    # ==================================================
    # 4. GLOBAL INTENTS
    # ==================================================

    if intent == "greeting":
        return "Hello 👋 How can I assist you today?"

    if intent == "know_orders":
        return order_service.get_user_orders(current_user)

    # ==================================================
    # 5. START NEW FLOWS
    # ==================================================

    if intent == "track_order":
        memory["awaiting_track_choice"] = True
        return "Do you know the Order ID you want to track? (yes/no)"

    if intent == "cancel_order":
        memory["awaiting_cancel_choice"] = True
        return "Do you know the Order ID you want to cancel? (yes/no)"

    if intent == "return_orders":

        delivered = order_service.get_recent_orders_df(current_user)

        if delivered is None:
            return "You have no delivered orders to return."

        memory["recent_delivered_orders"] = delivered
        memory["awaiting_return_selection"] = True

        return track_flow.format_list(delivered, "return")

    if intent == "order_again":

        recent = order_service.get_recent_orders_df(current_user)

        if recent is None:
            return "You have no previous orders to repeat."

        memory["recent_orders"] = recent
        memory["awaiting_reorder_selection"] = True

        return track_flow.format_list(recent, "repeat")

    # ==================================================
    # 6. DIRECT BUY INTENT
    # Example: "I want to buy shoes"
    # ==================================================

    if intent == "buy_products":

        from services import product_service

        results = product_service.search_products(text)

        if not results.empty:
            memory["last_products"] = results
            return product_service.format_product_list(results)

        return "I couldn't find that product to purchase. Could you try another search?"

    # ==================================================
    # 7. FALLBACK FOR KNOWN BUT UNBUILT INTENTS
    # ==================================================

    return (
        "🤖 I understand you want to "
        + intent.replace("_", " ")
        + ", but I'm still learning how to do that!"
    )