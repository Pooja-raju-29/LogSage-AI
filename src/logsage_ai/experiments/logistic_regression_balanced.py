import pandas as pd
from sklearn.linear_model import LogisticRegression

from logsage_ai.data_preparation.data_split import load_data, split_data
from logsage_ai.experiments.preprocessing import select_features, scale_features
from logsage_ai.models.model_evaluation import evaluate_model

# 1. Load the dataset
df = load_data()

# 2. Chronological train-test split
train_df, test_df = split_data(df)

print("Training dataset:", train_df.shape)
print("Testing dataset:", test_df.shape)

# 3. Feature selection
X_train, X_test, y_train, y_test = select_features(
    train_df, test_df
)

# 4. Feature scaling
X_train_scaled, X_test_scaled, scaler = scale_features(
    X_train, X_test
)

# 5. Initialize class-weighted Logistic Regression
model = LogisticRegression(class_weight="balanced")

# 6. Train the model
model.fit(X_train_scaled, y_train)

print("\nBalanced Logistic Regression training completed!")

# 7. Make predictions
y_pred = model.predict(X_test_scaled)

# 8. Predict probabilities
y_prob = model.predict_proba(X_test_scaled)[:, 1]

# 9. Check prediction distribution
print("\nPredicted class distribution:")
print(pd.Series(y_pred).value_counts())

# 10. Evaluate the model
evaluate_model(y_test, y_pred, y_prob)