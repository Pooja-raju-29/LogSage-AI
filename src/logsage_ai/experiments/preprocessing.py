from sklearn.preprocessing import StandardScaler
from logsage_ai.data_preparation.data_split import load_data, split_data


# Feature selection
def select_features(train_df, test_df):

    features = ["LogLevel_Encoded", "MessageLength"]

    X_train = train_df[features]
    y_train = train_df["Anomaly_Label"]

    X_test = test_df[features]
    y_test = test_df["Anomaly_Label"]

    return X_train, X_test, y_train, y_test


# Feature scaling
def scale_features(X_train, X_test):

    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    return X_train_scaled, X_test_scaled, scaler


# Test this file independently
if __name__ == "__main__":

    df = load_data()

    train_df, test_df = split_data(df)

    X_train, X_test, y_train, y_test = select_features(
        train_df, test_df
    )

    X_train_scaled, X_test_scaled, scaler = scale_features(
        X_train, X_test
    )

    print("X_train shape:", X_train.shape)
    print("X_test shape:", X_test.shape)

    print("\nOriginal training features:")
    print(X_train.head())

    print("\nScaled training features:")
    print(X_train_scaled[:5])