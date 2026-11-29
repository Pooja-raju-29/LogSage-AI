import pandas as pd
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier

from logsage_ai.data_preparation.preprocessing_rf import (
    X_train, X_test, y_train, y_test, encoder
)
from logsage_ai.models.model_evaluation import evaluate_model

# Initialize Random Forest
model = RandomForestClassifier(
    n_estimators=100,
    class_weight="balanced",
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

print("\nRandom Forest training completed!")

# Predictions
y_pred = model.predict(X_test)

# Prediction probabilities
y_prob = model.predict_proba(X_test)[:, 1]

# Prediction distribution
print("\nPredicted class distribution:")
print(pd.Series(y_pred).value_counts())

# Model evaluation
evaluate_model(y_test, y_pred, y_prob)

# Create artifacts folder
Path("artifacts").mkdir(exist_ok=True)

# Save trained Random Forest model
joblib.dump(model, "artifacts/random_forest.joblib")

print("\nRandom Forest model saved successfully!")

# Save trained One-Hot Encoder
joblib.dump(encoder, "artifacts/encoder.joblib")

print("One-Hot Encoder saved successfully!")