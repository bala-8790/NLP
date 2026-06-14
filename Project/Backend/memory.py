import pandas as pd
import os
import csv
from datetime import datetime

CHAT_LOG_FILE = "F:/personal/project/Project/Data sets/chat_logs.csv"

COLUMNS = [
    "conversation_id",
    "user_id",
    "message",
    "reply",
    "timestamp"
]

def save_chat_log(user_id, conversation_id, message, reply):

    row = {
        "conversation_id": str(conversation_id),
        "user_id": str(user_id),
        "message": str(message),
        "reply": str(reply),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    file_exists = os.path.exists(CHAT_LOG_FILE)

    with open(CHAT_LOG_FILE, "a", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(f, fieldnames=COLUMNS)

        if not file_exists or os.path.getsize(CHAT_LOG_FILE) == 0:
            writer.writeheader()

        writer.writerow(row)