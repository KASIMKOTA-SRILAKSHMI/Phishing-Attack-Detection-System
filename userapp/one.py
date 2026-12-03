import pickle

# Load the model
with open("../rfc.pkl", "rb") as f:
    model = pickle.load(f)
import pandas as pd

# Load your dataset
df = pd.read_csv("../phishing_attack/clean.csv")

# Separate features (X) and labels (y)
X_test = df.drop("CLASS_LABEL", axis=1)  # replace 'label' with your column name
y_test = df["CLASS_LABEL"]
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import json

# Predict
y_pred = model.predict(X_test)

# Compute metrics
metrics = {
    "accuracy": round(accuracy_score(y_test, y_pred) * 100, 2),
    "precision": round(precision_score(y_test, y_pred) * 100, 2),
    "recall": round(recall_score(y_test, y_pred) * 100, 2),
    "f1": round(f1_score(y_test, y_pred) * 100, 2),
}

# Save to metrics.json
with open("metrics.json", "w") as f:
    json.dump(metrics, f)

print("Metrics saved:", metrics)
