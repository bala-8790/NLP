from fastapi import FastAPI
# from pydantic import BaseModel
# from fastapi.middleware.cors import CORSMiddleware
# import pandas as pd
# import os

# from chatbot import get_response, set_current_user, start_new_conversation
# from auth import authenticate

=========================
CONFIG
=========================

# DATA_PATH = "F:/personal/project/Project/Data sets/ecommerce_datase"

# USERS_FILE = DATA_PATH + "users.csv"
# CHAT_LOG_FILE = DATA_PATH + "chat_logs.csv"
# ESCALATION_FILE = DATA_PATH + "escalations.csv"

# app = FastAPI()

=========================
CORS
=========================

# app.add_middleware(
    # CORSMiddleware,
    # allow_origins=["*"],
    # allow_credentials=True,
    # allow_methods=["*"],
    # allow_headers=["*"],
# )

=========================
REQUEST MODELS
=========================

# class LoginData(BaseModel):
    # email: str
    # password: str


# class ChatRequest(BaseModel):
    # user_id: str
    # text: str


# class RegisterData(BaseModel):
    # email: str
    # password: str


# class RenameConversation(BaseModel):
    # conv_id: str
    # new_name: str


=========================
LOGIN
=========================

# @app.post("/login")
# def login(data: LoginData):

    # result = authenticate(data.email, data.password)

    # if result:

        # set_current_user(result["user_id"])

        # return {
            # "status": "success",
            # "user_id": result["user_id"],
            # "role": result["role"]
        # }

    # return {"status": "failed"}


=========================
CHAT
=========================

# @app.post("/chat")
# def chat(data: ChatRequest):

    # set_current_user(data.user_id)

    # reply = get_response(data.text)

    # return {"reply": reply}


=========================
REGISTER USER
=========================

# @app.post("/register")
# def register(data: RegisterData):

    # if not os.path.exists(USERS_FILE):
        # return {"error": "users.csv not found"}

    # users = pd.read_csv(USERS_FILE)

    # if data.email in users["email"].values:
        # return {"status": "email_exists"}

    # new_id = "U" + str(len(users) + 1).zfill(2)

    # new_user = {
        # "user_id": new_id,
        # "name": data.email.split("@")[0],
        # "email": data.email,
        # "password": data.password,
        # "role": "user"
    # }

    # users = pd.concat([users, pd.DataFrame([new_user])])

    # users.to_csv(USERS_FILE, index=False)

    # return {"status": "registered", "user_id": new_id}


=========================
USER CONVERSATIONS
=========================

# @app.get("/user/conversations/{user_id}")
# def get_user_conversations(user_id: str):

    # if not os.path.exists(CHAT_LOG_FILE):
        # return []

    # logs = pd.read_csv(CHAT_LOG_FILE)

    # user_logs = logs[logs["user_id"] == user_id]

    # conversations = user_logs["conversation_id"].unique().tolist()

    # return conversations


=========================
GET SINGLE CONVERSATION
=========================

# @app.get("/user/conversation/{conv_id}")
# def get_conversation(conv_id: str):

    # if not os.path.exists(CHAT_LOG_FILE):
        # return []

    # logs = pd.read_csv(CHAT_LOG_FILE)

    # conv = logs[logs["conversation_id"] == conv_id]

    # return conv.fillna("").to_dict(orient="records")


=========================
START NEW CONVERSATION
=========================

# @app.post("/conversation/new/{user_id}")
# def new_conversation(user_id: str):

    # set_current_user(user_id)

    # start_new_conversation()

    # return {"status": "new_started"}


=========================
RENAME CONVERSATION
=========================

# @app.post("/conversation/rename")
# def rename_conversation(data: RenameConversation):

    # if not os.path.exists(CHAT_LOG_FILE):
        # return {"error": "chat log not found"}

    # logs = pd.read_csv(CHAT_LOG_FILE)

    # logs.loc[logs["conversation_id"] == data.conv_id, "conversation_id"] = data.new_name

    # logs.to_csv(CHAT_LOG_FILE, index=False)

    # return {"status": "renamed"}


=========================
DELETE CONVERSATION
=========================

# @app.delete("/conversation/delete/{conv_id}")
# def delete_conversation(conv_id: str):

    # if not os.path.exists(CHAT_LOG_FILE):
        # return {"error": "chat log not found"}

    # logs = pd.read_csv(CHAT_LOG_FILE)

    # logs = logs[logs["conversation_id"] != conv_id]

    # logs.to_csv(CHAT_LOG_FILE, index=False)

    # return {"status": "deleted"}


=========================
ADMIN: VIEW CHATS
=========================

# @app.get("/admin/chats")
# def view_chats():

    # if not os.path.exists(CHAT_LOG_FILE):
        # return []

    # logs = pd.read_csv(CHAT_LOG_FILE)

    # return logs.fillna("").to_dict(orient="records")


=========================
ADMIN: VIEW ESCALATIONS
=========================

# @app.get("/admin/escalations")
# def view_escalations():

    # if not os.path.exists(ESCALATION_FILE):
        # return []

    # logs = pd.read_csv(ESCALATION_FILE)

    # return logs.fillna("").to_dict(orient="records")