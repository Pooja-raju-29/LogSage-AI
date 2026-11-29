from sklearn.preprocessing import OneHotEncoder
from logsage_ai.data_preparation.data_split import load_data, split_data
import pandas as pd

# Load and split dataset
df = load_data()
train_df, test_df = split_data(df)

# Initialize One-Hot Encoder
encoder = OneHotEncoder(
    handle_unknown="ignore",
    sparse_output=False
)

# Fit on training data and transform
train_encoded = encoder.fit_transform(train_df[["Component"]])

# Transform testing data
test_encoded = encoder.transform(test_df[["Component"]])

# Get encoded column names
columns = encoder.get_feature_names_out(["Component"])

# Convert into DataFrame
train_components = pd.DataFrame(
    train_encoded,
    columns=columns,
    index=train_df.index
)

test_components = pd.DataFrame(
    test_encoded,
    columns=columns,
    index=test_df.index
)

print("Encoded training shape:", train_components.shape)
print("Encoded testing shape:", test_components.shape)

print("\nEncoded columns:")
print(columns)

# Select existing numerical features
features = ["LogLevel_Encoded", "MessageLength"]

# Combine numerical and encoded features
X_train = pd.concat(
    [train_df[features], train_components], axis=1
)

X_test = pd.concat(
    [test_df[features], test_components], axis=1
)

# Target variable
y_train = train_df["Anomaly_Label"]
y_test = test_df["Anomaly_Label"]

# Verify final dataset
print("\nFinal X_train shape:", X_train.shape)
print("Final X_test shape:", X_test.shape)
print("y_train shape:", y_train.shape)
print("y_test shape:", y_test.shape)