import pandas as pd

level_mapping = {
    "DEBUG": 0,
    "INFO": 0,
    "WARNING": 1,
    "WARN": 1,
    "ERROR": 2,
    "CRITICAL": 3
}


def prepare_features(log_level, component, content, encoder):

    # 1. Create a DataFrame
    df = pd.DataFrame({
        "LogLevel": [log_level],
        "Component": [component],
        "Content": [content]
    })

    # 2. Encode log level
    df["LogLevel_Encoded"] = df["LogLevel"].map(level_mapping)

    if df["LogLevel_Encoded"].isnull().any():
        raise ValueError("Unsupported log level")

    # 3. Calculate message length
    df["MessageLength"] = df["Content"].fillna("").str.len()

    # 4. Encode component using saved encoder
    encoded = encoder.transform(df[["Component"]])

    columns = encoder.get_feature_names_out(["Component"])

    encoded_components = pd.DataFrame(
        encoded,
        columns=columns,
        index=df.index
    )

    # 5. Select numerical features
    features = ["LogLevel_Encoded", "MessageLength"]

    # 6. Combine all features
    X = pd.concat(
        [df[features], encoded_components],
        axis=1
    )

    return X