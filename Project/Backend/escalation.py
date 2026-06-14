import pandas as pd
import os
from datetime import datetime
import uuid

DATA_PATH = "F:/personal/project/Project/Data sets/"
ESCALATION_FILE = os.path.join(DATA_PATH, "escalations.csv")


def create_escalation(user_id, message, reason="Low confidence"):

    ticket_id = "ESC-" + str(uuid.uuid4())[:8].upper()

    row = {
        "ticket_id": ticket_id,
        "user_id": user_id,
        "message": message,
        "reason": reason,
        "status": "Open",
        "agent_reply": "",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if os.path.exists(ESCALATION_FILE):
        df = pd.read_csv(ESCALATION_FILE)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])

    df.to_csv(ESCALATION_FILE, index=False)

    return ticket_id


def get_all_escalations():

    if not os.path.exists(ESCALATION_FILE):
        return []

    df = pd.read_csv(ESCALATION_FILE).fillna("")
    return df.to_dict(orient="records")


def resolve_ticket(ticket_id, reply):

    if not os.path.exists(ESCALATION_FILE):
        return False

    df = pd.read_csv(ESCALATION_FILE)

    df.loc[df["ticket_id"] == ticket_id, "status"] = "Resolved"
    df.loc[df["ticket_id"] == ticket_id, "agent_reply"] = reply

    df.to_csv(ESCALATION_FILE, index=False)

    return True