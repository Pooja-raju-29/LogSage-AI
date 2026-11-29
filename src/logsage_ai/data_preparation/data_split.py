import pandas as pd
from pathlib import Path
# Load dataset
def load_data():
    df = pd.read_csv("data/processed_data/openstack_features.csv")

    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df = df.sort_values("Timestamp").reset_index(drop=True)

    return df
# Chronological train-test split
def split_data(df):

    split_index = int(len(df) * 0.8)

    train_df = df.iloc[:split_index].copy()
    test_df = df.iloc[split_index:].copy()

    return train_df, test_df

# Validate VM overlap
def validate_vm_overlap(train_df, test_df):

    text = Path("data/raw/OpenStack/anomaly_labels.txt").read_text()

    vm_ids = []

    for word in text.split():
        if len(word) == 36 and word.count("-") == 4:
            vm_ids.append(word)

    print("\nAnomalous VM distribution:")

    for vm_id in vm_ids:

        train_count = train_df["LogMessage"].str.contains(
            vm_id, regex=False, na=False
        ).sum()

        test_count = test_df["LogMessage"].str.contains(
            vm_id, regex=False, na=False
        ).sum()

        print("\nVM ID:", vm_id)
        print("Training:", train_count)
        print("Testing:", test_count)


# Test this file independently
if __name__ == "__main__":

    df = load_data()

    train_df, test_df = split_data(df)

    print("Dataset shape:", df.shape)

    print("\nTraining dataset shape:", train_df.shape)
    print(train_df["Anomaly_Label"].value_counts())

    print("\nTesting dataset shape:", test_df.shape)
    print(test_df["Anomaly_Label"].value_counts())

    print("\nTraining end:", train_df["Timestamp"].max())
    print("Testing start:", test_df["Timestamp"].min())

    validate_vm_overlap(train_df, test_df)