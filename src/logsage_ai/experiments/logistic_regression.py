from sklearn.linear_model import LogisticRegression
from logsage_ai.data_preparation.data_split import load_data, split_data
from logsage_ai.experiments.preprocessing import select_features, scale_features
from logsage_ai.models.model_evaluation import evaluate_model
import pandas as pd


# Load dataset
df = load_data()

# Split dataset
train_df, test_df = split_data(df)

# Select features
X_train, X_test, y_train, y_test = select_features(
    train_df, test_df
)

# Scale features
X_train_scaled, X_test_scaled, scaler = scale_features(
    X_train, X_test
)

# Initialize Logistic Regression
model = LogisticRegression()

# Train model
model.fit(X_train_scaled, y_train)

print("\nLogistic Regression training completed!")
# Generate predictions
y_pred = model.predict(X_test_scaled)

print("\nFirst 10 predictions:")
print(y_pred[:10])

print("\nFirst 10 actual labels:")
print(y_test.head(10).values)

print("\nPredicted class distribution:")
print(pd.Series(y_pred).value_counts())
# Generate prediction probabilities
y_prob = model.predict_proba(X_test_scaled)[:, 1]

# Evaluate the model
evaluate_model(y_test, y_pred, y_prob)