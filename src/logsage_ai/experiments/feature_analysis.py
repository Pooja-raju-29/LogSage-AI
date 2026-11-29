from logsage_ai.data_preparation.data_split import load_data, split_data

df = load_data()
train_df, test_df = split_data(df)

print("Number of unique components:")
print(train_df["Component"].nunique())

print("\nComponent distribution:")
print(train_df["Component"].value_counts())

print("\nClass distribution by component:")
print(
    train_df.groupby(
        ["Component", "Anomaly_Label"]
    ).size().unstack(fill_value=0)
)