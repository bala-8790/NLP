import pandas as pd

DATA_PATH = "F:/personal/project/Project/Data sets/"

def authenticate(email, password):
    users = pd.read_csv(DATA_PATH + "users.csv")

    users["email"] = users["email"].str.strip()
    users["password"] = users["password"].astype(str).str.strip()

    email = email.strip()
    password = str(password).strip()

    user = users[
        (users["email"] == email) &
        (users["password"] == password)
    ]

    if not user.empty:
        return {
            "user_id": user.iloc[0]["user_id"],
            "role": user.iloc[0]["role"]
        }

    return None