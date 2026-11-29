
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load the processed normal1 dataset
df = pd.read_csv("data/processed_data/openstack_normal1.csv")

# 2. Check the dataset
print("Total logs:", len(df))
print("\nLog levels:")
print(df["LogLevel"].value_counts())

# 3. Log Level Distribution
df["LogLevel"].value_counts().plot(kind="bar")

plt.title("Log Level Distribution")
plt.xlabel("Log Level")
plt.ylabel("Number of Logs")
plt.tight_layout()
plt.show()

# 4. Component-wise Log Distribution
df["Component"].value_counts().plot(kind="barh")

plt.title("Component-wise Log Distribution")
plt.xlabel("Number of Logs")
plt.ylabel("Component")
plt.tight_layout()
plt.show()

# 5. Logs Per Minute
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

logs_per_minute = df.set_index("Timestamp").resample("1min").size()

logs_per_minute.plot(kind="line")

plt.title("Logs Per Minute")
plt.xlabel("Time")
plt.ylabel("Number of Logs")
plt.tight_layout()
plt.show()
