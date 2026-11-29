from pathlib import Path
import pandas as pd

from logsage_ai.inference.log_parser import parse_log
from logsage_ai.inference.predictor import model, encoder
from logsage_ai.inference.preprocessing import level_mapping


def batch_predict(file_path):

    # 1. Read and parse raw logs
    records = []
    invalid_count = 0

    with open(file_path, "r", encoding="utf-8") as file:

        for raw_log in file:

            try:
                parsed = parse_log(raw_log)

                if parsed["LogLevel"] not in level_mapping:
                    raise ValueError("Unsupported log level")

                parsed["LogMessage"] = raw_log
                records.append(parsed)

            except ValueError:
                invalid_count += 1

    if not records:
        raise ValueError("No valid logs found")

    df = pd.DataFrame(records)

    # 2. Feature engineering
    df["LogLevel_Encoded"] = df["LogLevel"].map(level_mapping)

    df["MessageLength"] = df["Content"].fillna("").str.len()

    # 3. One-Hot Encoding
    encoded = encoder.transform(df[["Component"]])

    columns = encoder.get_feature_names_out(["Component"])

    encoded_components = pd.DataFrame(
        encoded,
        columns=columns,
        index=df.index
    )

    # 4. Combine features
    features = ["LogLevel_Encoded", "MessageLength"]

    X = pd.concat(
        [df[features], encoded_components],
        axis=1
    )

    # 5. Batch prediction
    df["Prediction"] = model.predict(X)
    df["Anomaly_Score"] = model.predict_proba(X)[:, 1]

    # 6. Display summary
    print("Valid logs:", len(df))
    print("Invalid logs:", invalid_count)
    print("Input feature shape:", X.shape)

    print("\nPrediction distribution:")
    print(df["Prediction"].value_counts())

    return df


if __name__ == "__main__":

    file_path = Path(
        "data/raw/OpenStack/openstack_abnormal.log"
    )

    results = batch_predict(file_path)

    # Create output folder
    output_dir = Path("data/predictions")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save all prediction results
    results.to_csv(
        output_dir / "prediction_results.csv",
        index=False
    )

    # Extract suspicious logs
    suspicious_logs = results[
        results["Prediction"] == 1
    ]

    # Save suspicious logs
    suspicious_logs.to_csv(
        output_dir / "suspicious_logs.csv",
        index=False
    )

    print("\nPrediction results saved successfully!")
    print("Suspicious logs saved successfully!")
    print("Total saved records:", len(results))
    print("Total suspicious records:", len(suspicious_logs))