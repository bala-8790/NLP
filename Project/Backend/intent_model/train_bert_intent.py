import os
import shutil
import pandas as pd
import numpy as np
import joblib
import torch

from datasets import Dataset
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments,
    EarlyStoppingCallback
)

from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score

# =========================
# GPU CHECK
# =========================

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

# =========================
# CONFIG
# =========================

DATA_PATH = "F:/personal/project/Project/Data sets/final_training_intent1.csv"
MODEL_SAVE_PATH = "F:/personal/project/Project/backend/bert_intent_model"
LABEL_ENCODER_PATH = "F:/personal/project/Project/backend/label_encoder.pkl"

MAX_LENGTH = 64   # Reduce memory usage
BATCH_SIZE = 16

# =========================
# LOAD DATA
# =========================

print("Loading dataset...")
df = pd.read_csv(DATA_PATH)
df = df.dropna()

print("Total samples:", len(df))
print("\nIntent distribution:\n")
print(df["intent"].value_counts())

# =========================
# ENCODE LABELS
# =========================

label_encoder = LabelEncoder()
df["label"] = label_encoder.fit_transform(df["intent"])

joblib.dump(label_encoder, LABEL_ENCODER_PATH)

# =========================
# TRAIN / VALID SPLIT
# =========================

train_df, val_df = train_test_split(
    df,
    test_size=0.2,
    random_state=42,
    stratify=df["label"]
)

train_dataset = Dataset.from_pandas(train_df)
val_dataset = Dataset.from_pandas(val_df)

# =========================
# TOKENIZATION
# =========================

tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")

def tokenize(batch):
    return tokenizer(
        batch["query"],
        padding="max_length",
        truncation=True,
        max_length=MAX_LENGTH
    )

train_dataset = train_dataset.map(tokenize, batched=True)
val_dataset = val_dataset.map(tokenize, batched=True)

train_dataset.set_format("torch", columns=["input_ids", "attention_mask", "label"])
val_dataset.set_format("torch", columns=["input_ids", "attention_mask", "label"])

# =========================
# LOAD MODEL
# =========================

model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased",
    num_labels=len(label_encoder.classes_)
)

model.to(device)

# =========================
# METRICS
# =========================

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=1)
    return {
        "accuracy": accuracy_score(labels, preds),
        "f1": f1_score(labels, preds, average="weighted")
    }

# =========================
# TRAINING ARGUMENTS (GPU OPTIMIZED)
# =========================

training_args = TrainingArguments(
    output_dir="F:/personal/project/Project/backend",
    num_train_epochs=8,
    per_device_train_batch_size=BATCH_SIZE,
    per_device_eval_batch_size=BATCH_SIZE,
    learning_rate=2e-5,
    weight_decay=0.01,
    warmup_ratio=0.1,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="f1",
    logging_steps=50,
    fp16=torch.cuda.is_available(),  # Mixed precision for GPU
    save_total_limit=2
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    compute_metrics=compute_metrics,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=2)]
)

# =========================
# TRAIN
# =========================

print("\nTraining started...\n")
trainer.train()

print("\nFinal Evaluation:")
metrics = trainer.evaluate()
print(metrics)

# =========================
# SAVE MODEL
# =========================

print("\nSaving best model...")

if os.path.exists(MODEL_SAVE_PATH):
    shutil.rmtree(MODEL_SAVE_PATH)

trainer.save_model(MODEL_SAVE_PATH)
tokenizer.save_pretrained(MODEL_SAVE_PATH)

print("Model saved successfully!")