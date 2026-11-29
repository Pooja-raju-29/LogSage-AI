import pandas as pd

# 1. Load labeled data
df = pd.read_csv("data/processed_data/openstack_labeled.csv")

# 2. Encode log levels
level_mapping = {
    "DEBUG": 0,
    "INFO": 0,
    "WARNING": 1,
    "WARN": 1,
    "ERROR": 2,
    "CRITICAL": 3
}

df["LogLevel_Encoded"] = df["LogLevel"].map(level_mapping)

# 3. Convert timestamp
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# 4. Extract time-based features
df["Hour"] = df["Timestamp"].dt.hour
df["DayOfWeek"] = df["Timestamp"].dt.day_of_week

# 5. Calculate message length
df["MessageLength"] = df["Content"].fillna("").str.len()

# 6. Select ML features and target
features = [
    "LogLevel_Encoded",
    "Hour",
    "DayOfWeek",
    "MessageLength"
]

# 7. Display results
print(df[features + ["Anomaly_Label"]].head(10))

# 8. Check missing values
print("\nMissing values:")
print(df[features].isnull().sum())

# 9. Save feature-engineered data
df.to_csv(
    "data/processed_data/openstack_features.csv",
    index=False
)
print("Feature engineering completed successfully!")