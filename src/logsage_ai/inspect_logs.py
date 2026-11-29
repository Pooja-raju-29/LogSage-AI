
from pathlib import Path
import pandas as pd
def preprocess_logs(file_name):

    # Read raw log file
    file_path = Path("data/raw/OpenStack") / file_name

    with open(file_path, "r", encoding="utf-8") as file:
        logs = file.readlines()

    # Convert into DataFrame
    df = pd.DataFrame(logs, columns=["LogMessage"])

    # Basic data quality checks
    print("\nFile:", file_name)
    print("Total log lines:", len(df))
    print("Empty lines:", df["LogMessage"].str.strip().eq("").sum())
    print("Duplicate logs:", df.duplicated().sum())
    print("Missing values:", df.isnull().sum())
    # Extract log fields
    df["LogLevel"] = df["LogMessage"].str.split().str[4]
    df["Component"] = df["LogMessage"].str.split().str[5]
    df["Date"] = df["LogMessage"].str.split().str[1]
    df["Time"] = df["LogMessage"].str.split().str[2]
    df["Content"] = df["LogMessage"].str.split(n=6).str[6]
    # Create timestamp
    df["Timestamp"] = pd.to_datetime(
        df["Date"] + " " + df["Time"],
        errors="coerce"
    )
    # Handle missing Content
    df["Content"] = df["Content"].fillna("")
    # Validate extracted columns
    print("\nMissing values after extraction:")
    print(df[["Timestamp", "LogLevel", "Component", "Content"]].isnull().sum())
    # Display log levels
    print("\nLog levels:")
    print(df["LogLevel"].value_counts())
    # Display first 5 records
    print("\nFirst 5 records:")
    print(df[["Timestamp", "LogLevel", "Component"]].head())
    return df
df = preprocess_logs("openstack_abnormal.log")
df.to_csv("data/processed_data/openstack_abnormal.csv", index=False)
print("Abnormal processed data saved successfully!")
# vm_id = "544fd51c-4edc-4780-baae-ba1d80a0acfc"
# print(df["LogMessage"].str.contains(vm_id, regex=False).sum())
vm_ids = [
    "544fd51c-4edc-4780-baae-ba1d80a0acfc",
    "ae651dff-c7ad-43d6-ac96-bbcd820ccca8",
    "a445709b-6ad0-40ec-8860-bec60b6ca0c2",
    "1643649d-2f42-4303-bfcd-7798baec19f9"
]
matching_logs = df[df["LogMessage"].str.contains("|".join(vm_ids), regex=True)]
print(matching_logs[["Timestamp", "LogLevel", "Component"]].head(10))
print(matching_logs["Content"].head(10).to_string(index=False))
print(matching_logs["Content"].iloc[0])
print(df.loc[11900:11910, ["Timestamp", "LogLevel", "Component", "Content"]].to_string(index=True))