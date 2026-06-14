from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import pandas as pd
import os

# =========================
# IMPORT MODULES
# =========================
import session
import memory
from handlers import intent_handler
from auth import authenticate

# NEW FEATURES
from ner import extract_entities
from escalation import (
    create_escalation,
    get_all_escalations,
    resolve_ticket
)
from auto_learn import generate_training_data

# =========================
# CONFIG
# =========================
DATA_PATH = "F:/personal/project/Project/Data sets/"

USERS_FILE = os.path.join(DATA_PATH, "users.csv")
CHAT_LOG_FILE = os.path.join(DATA_PATH, "chat_logs.csv")
ESCALATION_FILE = os.path.join(DATA_PATH, "escalations.csv")

app = FastAPI()

# Global in-memory sessions
conversation_memory = {}

# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# REQUEST MODELS
# =========================

class LoginData(BaseModel):
    email: str
    password: str


class ChatRequest(BaseModel):
    user_id: str
    text: str
    conversation_id: Optional[str] = "web_session_default"


class RegisterData(BaseModel):
    email: str
    password: str


class RenameConversation(BaseModel):
    conv_id: str
    new_name: str


class ResolveTicket(BaseModel):
    ticket_id: str
    reply: str


# =========================
# AUTH
# =========================

@app.post("/login")
def login(data: LoginData):

    result = authenticate(data.email, data.password)

    if result:

        session.initialize_user_memory(
            result["user_id"],
            conversation_memory
        )

        return {
            "status": "success",
            "user_id": result["user_id"],
            "role": result["role"]
        }

    return {"status": "failed"}


@app.post("/register")
def register(data: RegisterData):

    if not os.path.exists(USERS_FILE):
        return {"error": "users.csv not found"}

    users = pd.read_csv(USERS_FILE)

    users["email"] = users["email"].astype(str).str.strip()

    if data.email.strip() in users["email"].values:
        return {"status": "email_exists"}

    new_id = "U" + str(len(users) + 1).zfill(2)

    new_user = {
        "user_id": new_id,
        "name": data.email.split("@")[0],
        "email": data.email.strip(),
        "password": data.password.strip(),
        "role": "user"
    }

    users = pd.concat(
        [users, pd.DataFrame([new_user])],
        ignore_index=True
    )

    users.to_csv(USERS_FILE, index=False)

    return {
        "status": "registered",
        "user_id": new_id
    }


# =========================
# CHAT SYSTEM
# =========================

@app.post("/chat")
def chat(data: ChatRequest):

    # Create / restore user state
    user_state = session.initialize_user_memory(
        data.user_id,
        conversation_memory
    )

    # =====================
    # NER
    # =====================
    entities = extract_entities(data.text)

    # Store entities in session memory
    user_state["last_entities"] = entities

    # =====================
    # BOT RESPONSE
    # =====================
    reply = intent_handler.handle_response(
        data.text,
        data.user_id,
        user_state
    )

    # =====================
    # ESCALATION CHECK
    # =====================
    escalation_trigger_words = [
        "not understood",
        "didn't understand",
        "still learning",
        "fallback",
        "unable",
        "cannot help"
    ]

    lower_reply = str(reply).lower()

    escalated = False
    ticket_id = None

    if any(word in lower_reply for word in escalation_trigger_words):

        ticket_id = create_escalation(
            data.user_id,
            data.text,
            "AI Failed / Low Confidence"
        )

        reply += f"\n\n📞 Escalated to human support.\nTicket ID: {ticket_id}"

        escalated = True

    # =====================
    # SAVE CHAT LOG
    # =====================
    memory.save_chat_log(
        data.user_id,
        data.conversation_id,
        data.text,
        reply
    )

    # =====================
    # RESPONSE
    # =====================
    return {
        "reply": reply,
        "entities": entities,
        "escalated": escalated,
        "ticket_id": ticket_id
    }


# =========================
# USER CONVERSATIONS
# =========================

@app.get("/user/conversations/{user_id}")
def get_user_conversations(user_id: str):

    if not os.path.exists(CHAT_LOG_FILE):
        return []

    logs = pd.read_csv(CHAT_LOG_FILE)

    logs["user_id"] = logs["user_id"].astype(str)

    user_logs = logs[logs["user_id"] == str(user_id)]

    if user_logs.empty:
        return []

    result = []

    grouped = user_logs.groupby(
        "conversation_id",
        sort=False
    )

    for conv_id, group in grouped:

        first_row = group.iloc[0]

        result.append({
            "conversation_id": str(conv_id),
            "title": str(first_row["message"])[:30],
            "timestamp": str(group.iloc[-1]["timestamp"])
        })

    result.reverse()

    return result


@app.get("/user/conversation/{conv_id}")
def get_conversation(conv_id: str):

    if not os.path.exists(CHAT_LOG_FILE):
        return []

    logs = pd.read_csv(CHAT_LOG_FILE)

    logs["conversation_id"] = logs["conversation_id"].astype(str)

    conv = logs[
        logs["conversation_id"] == str(conv_id)
    ]

    return conv.fillna("").to_dict(orient="records")


@app.post("/conversation/new/{user_id}")
def new_conversation(user_id: str):

    uid = str(user_id)

    if uid in conversation_memory:
        del conversation_memory[uid]

    session.initialize_user_memory(
        uid,
        conversation_memory
    )

    new_id = session.generate_conversation_id()

    return {
        "status": "new_started",
        "conversation_id": new_id
    }


@app.delete("/conversation/delete/{conv_id}")
def delete_conversation(conv_id: str):

    if not os.path.exists(CHAT_LOG_FILE):
        return {"error": "chat log not found"}

    logs = pd.read_csv(CHAT_LOG_FILE)

    logs["conversation_id"] = logs["conversation_id"].astype(str)

    logs = logs[
        logs["conversation_id"] != str(conv_id)
    ]

    logs.to_csv(CHAT_LOG_FILE, index=False)

    return {"status": "deleted"}


# =========================
# ADMIN PANEL
# =========================

@app.get("/admin/chats")
def view_chats():

    if not os.path.exists(CHAT_LOG_FILE):
        return []

    return pd.read_csv(
        CHAT_LOG_FILE
    ).fillna("").to_dict(orient="records")


@app.get("/admin/escalations")
def view_escalations():

    return get_all_escalations()


@app.post("/admin/resolve-ticket")
def admin_resolve_ticket(data: ResolveTicket):

    success = resolve_ticket(
        data.ticket_id,
        data.reply
    )

    if success:
        return {"status": "resolved"}

    return {"status": "failed"}


# =========================
# AUTO LEARNING
# =========================

@app.post("/admin/retrain-data")
def retrain_data():

    result = generate_training_data()

    return {
        "status": "success",
        "message": result
    }


# =========================
# HEALTH CHECK
# =========================

@app.get("/")
def home():
    return {
        "message": "AI Chatbot API Running"
    }