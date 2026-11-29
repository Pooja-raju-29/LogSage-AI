from pathlib import Path
from logsage_ai.data_preparation.data_split import load_data, split_data
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score, recall_score, f1_score

df = load_data()
train_df, test_df = split_data(df)

# Read affected VM IDs
text = Path("data/raw/OpenStack/anomaly_labels.txt").read_text()

vm_ids = [
    word for word in text.split()
    if len(word) == 36 and word.count("-") == 4
]

# Check each affected VM in training data
for vm_id in vm_ids:

    records = train_df[
        train_df["LogMessage"].str.contains(
            vm_id, regex=False, na=False
        )
    ]

    if not records.empty:
        print("\nVM ID:", vm_id)
        print("Total records:", len(records))
        print("Start time:", records["Timestamp"].min())
        print("End time:", records["Timestamp"].max())
# Create chronological validation split
train_subset = train_df[
    train_df["Timestamp"] < "2017-05-14 21:08:40.907"
].copy()

val_subset = train_df[
    train_df["Timestamp"] > "2017-05-14 21:08:42.508"
].copy()

# Verify training subset
print("\nTraining subset shape:", train_subset.shape)
print(train_subset["Anomaly_Label"].value_counts())

# Verify validation subset
print("\nValidation subset shape:", val_subset.shape)
print(val_subset["Anomaly_Label"].value_counts())

# Check excluded records
print("\nExcluded records:",
      len(train_df) - len(train_subset) - len(val_subset))

# One-Hot Encoding
encoder = OneHotEncoder(
    handle_unknown="ignore",
    sparse_output=False
)

train_encoded = encoder.fit_transform(
    train_subset[["Component"]]
)

val_encoded = encoder.transform(
    val_subset[["Component"]]
)

columns = encoder.get_feature_names_out(["Component"])

# Convert encoded features into DataFrames
train_components = pd.DataFrame(
    train_encoded,
    columns=columns,
    index=train_subset.index
)

val_components = pd.DataFrame(
    val_encoded,
    columns=columns,
    index=val_subset.index
)

# Combine features
features = ["LogLevel_Encoded", "MessageLength"]

X_train = pd.concat(
    [train_subset[features], train_components], axis=1
)

X_val = pd.concat(
    [val_subset[features], val_components], axis=1
)

y_train = train_subset["Anomaly_Label"]
y_val = val_subset["Anomaly_Label"]

# Train Random Forest
model = RandomForestClassifier(
    n_estimators=100,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train, y_train)

# Generate validation prediction scores
y_prob = model.predict_proba(X_val)[:, 1]

# Compare thresholds
thresholds = [0.5, 0.6, 0.7, 0.8, 0.9]

print("\nThreshold Evaluation Results:")

for threshold in thresholds:

    y_pred = (y_prob > threshold).astype(int)

    print("\nThreshold:", threshold)
    print("Precision:", precision_score(
        y_val, y_pred, zero_division=0
    ))
    print("Recall:", recall_score(
        y_val, y_pred, zero_division=0
    ))
    print("F1 Score:", f1_score(
        y_val, y_pred, zero_division=0
    ))
    print("Flagged records:", y_pred.sum())
print("\nPrediction Score Analysis:")
print("Minimum score:", y_prob.min())
print("Maximum score:", y_prob.max())
print(pd.Series(y_prob).describe())