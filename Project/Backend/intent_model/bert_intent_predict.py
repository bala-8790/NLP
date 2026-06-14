import torch
import torch.nn.functional as F
import joblib
import re
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification

# =========================
# CONFIG
# =========================

MODEL_PATH = "F:/personal/project/Project/backend/bert_intent_model"
LABEL_ENCODER_PATH = "F:/personal/project/Project/backend/label_encoder.pkl"
MAX_LENGTH = 64

CONFIDENCE_THRESHOLD = 0.30
MARGIN_THRESHOLD = 0.20

# =========================
# DEVICE (GPU / CPU)
# =========================

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

# =========================
# LOAD MODEL + TOKENIZER
# =========================

tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
label_encoder = joblib.load(LABEL_ENCODER_PATH)

model.to(device)
model.eval()

# =========================
# TEXT CLEANING
# =========================

def clean_text(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text


# =========================
# PREDICT FUNCTION
# role = user / admin
# Only admin sees terminal logs
# =========================

def predict_intent(text, role="user"):

    original_text = str(text)
    text = clean_text(text)

    # Empty / invalid input
    if len(text) == 0 or len(text) < 2:
        return "fallback", 0.0, 0.0

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding="max_length",
        max_length=MAX_LENGTH
    )

    # Move tensors to device
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():

        with torch.amp.autocast(
            device_type="cuda",
            enabled=torch.cuda.is_available()
        ):
            outputs = model(**inputs)
            probs = F.softmax(outputs.logits, dim=1)

    probs = probs.detach().cpu().numpy()[0]

    # =========================
    # TOP 2 PREDICTIONS
    # =========================

    top_two = probs.argsort()[-2:][::-1]

    top1 = top_two[0]
    top2 = top_two[1]

    confidence = float(probs[top1])
    margin = float(probs[top1] - probs[top2])

    predicted_intent = label_encoder.inverse_transform([top1])[0]

    # =========================
    # FALLBACK LOGIC
    # =========================

    if confidence < CONFIDENCE_THRESHOLD or margin < MARGIN_THRESHOLD:
        final_intent = "fallback"
    else:
        final_intent = predicted_intent

    # =========================
    # ADMIN ONLY DEBUG LOGS
    # =========================

    if str(role).lower() == "admin":

        print("\nPrediction Result")
        print("-------------------")
        print("Text:", original_text)
        print("Predicted Intent:", predicted_intent)
        print("Final Intent:", final_intent)
        print("Confidence:", round(confidence, 3))
        print("Margin:", round(margin, 3))

    return final_intent, confidence, margin


# =========================
# TEST LOOP
# =========================

if __name__ == "__main__":

    while True:

        text = input("\nUser: ")

        if text.lower() in ["exit", "quit"]:
            break

        # change role="admin" if you want logs in terminal
        intent, confidence, margin = predict_intent(
            text,
            role="admin"
        )

        if intent == "fallback":
            print("AI: Sorry, I didn’t understand that. Can you rephrase?")
        else:
            print("AI Intent:", intent)