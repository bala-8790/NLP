import pandas as pd
import os

DATA_PATH = "F:/personal/project/Project/Data sets/"
CHAT_FILE = os.path.join(DATA_PATH, "chat_logs.csv")
TRAIN_FILE = os.path.join(DATA_PATH, "auto_training_data.csv")


def generate_training_data():

    if not os.path.exists(CHAT_FILE):
        return "chat_logs.csv not found"

    chats = pd.read_csv(CHAT_FILE)

    rows = []

    for _, row in chats.iterrows():

        user_query = str(row["message"]).strip()
        bot_reply = str(row["reply"]).strip()

        if user_query and bot_reply:
            rows.append({
                "text": user_query,
                "response": bot_reply,
                "intent": "unknown"
            })

    df = pd.DataFrame(rows)
    df.to_csv(TRAIN_FILE, index=False)

    return f"{len(df)} rows exported to auto_training_data.csv"


def add_human_training(query, intent, response):

    if os.path.exists(TRAIN_FILE):
        df = pd.read_csv(TRAIN_FILE)
    else:
        df = pd.DataFrame(columns=["text", "intent", "response"])

    new_row = {
        "text": query,
        "intent": intent,
        "response": response
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(TRAIN_FILE, index=False)

    return "Added successfully"