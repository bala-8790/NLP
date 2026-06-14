import session
import memory
from handlers import intent_handler
from utils import text_utils

# ==========================================
# GLOBAL ACTIVE SESSION STORAGE
# ==========================================

conversation_memory = {}
current_conversation_id = session.generate_conversation_id()


# ==========================================
# CHATBOT CONSOLE MODE
# ==========================================

def chat():

    print("--- E-Commerce AI Assistant Active ---")

    # -----------------------------
    # LOGIN
    # -----------------------------
    user_id = input("Enter your User ID to start: ").strip()

    # 🔥 Ask role so only admin sees intent logs
    role = input("Enter Role (admin/user): ").strip().lower()

    if role not in ["admin", "user"]:
        role = "user"

    # -----------------------------
    # INIT USER MEMORY
    # -----------------------------
    user_state = session.initialize_user_memory(
        user_id,
        conversation_memory
    )

    print(f"\nWelcome back, User {user_id}! How can I help you today?")

    if role == "admin":
        print("🔐 Admin mode enabled. Intent logs visible.")

    # -----------------------------
    # CHAT LOOP
    # -----------------------------
    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Assistant: Goodbye! Have a great day! 🛍️")
            break

        # -----------------------------
        # CLEAN INPUT
        # -----------------------------
        cleaned_input = text_utils.clean_text(user_input)

        # -----------------------------
        # GET RESPONSE
        # Pass role so admin only sees logs
        # -----------------------------
        response = intent_handler.handle_response(
            cleaned_input,
            user_id,
            user_state,
            role
        )

        # -----------------------------
        # SHOW RESPONSE
        # -----------------------------
        print(f"Assistant: {response}")

        # -----------------------------
        # SAVE CHAT LOG
        # -----------------------------
        memory.save_chat_log(
            user_id,
            current_conversation_id,
            user_input,
            response
        )


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":

    try:
        chat()

    except KeyboardInterrupt:
        print("\nSession ended.")

    except Exception as e:
        print(f"An error occurred: {e}")