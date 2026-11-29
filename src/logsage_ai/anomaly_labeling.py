import pandas as pd
df = pd.read_csv("data/processed_data/openstack_abnormal.csv")
print("Total logs:", len(df))
print(df.head())
# VM IDs from anomaly_labels.txt
vm_ids = [
    "544fd51c-4edc-4780-baae-ba1d80a0acfc",
    "ae651dff-c7ad-43d6-ac96-bbcd820ccca8",
    "a445709b-6ad0-40ec-8860-bec60b6ca0c2",
    "1643649d-2f42-4303-bfcd-7798baec19f9"
]
# Check which logs contain these VM IDs
df["VM_Match"] = df["LogMessage"].str.contains(
    "|".join(vm_ids), regex=True, na=False
)
print(df["VM_Match"].value_counts())
for vm_id in vm_ids:
    count = df["LogMessage"].str.contains(
        vm_id, regex=False, na=False
    ).sum()

    print(vm_id, ":", count)
df["Anomaly_Label"] = df["VM_Match"].astype(int)

print(df["Anomaly_Label"].value_counts())

df.to_csv("data/processed_data/openstack_labeled.csv", index=False)
df.to_csv("data/processed_data/openstack_abnormal_labeled.csv", index=False)

print("Labeled data saved successfully!")