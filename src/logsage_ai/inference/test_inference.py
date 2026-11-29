import pandas as pd

from logsage_ai.inference.batch_predictor import batch_predict

# 1. Load original feature-engineered dataset
original_df = pd.read_csv(
    "data/processed_data/openstack_features.csv"
)

# 2. Generate inference results
inference_df = batch_predict(
    "data/raw/OpenStack/openstack_abnormal.log"
)

# 3. Verify record count and order
assert len(original_df) == len(inference_df), "Record count mismatch"

assert original_df["LogMessage"].equals(
    inference_df["LogMessage"]
), "Log record mismatch"

# 4. Compare features
features = [
    "LogLevel_Encoded",
    "MessageLength",
    "Component"
]

print("\nFeature Consistency Results:")

for feature in features:

    matches = original_df[feature] == inference_df[feature]

    print(f"\nFeature: {feature}")
    print("Matching records:", matches.sum())
    print("Mismatched records:", (~matches).sum())
    print("All matched:", matches.all())

from tempfile import TemporaryDirectory
from pathlib import Path

print("\nInvalid Log Handling Test:")

with TemporaryDirectory() as temp_dir:

    test_file = Path(temp_dir) / "test_logs.log"

    test_logs = [
        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 INFO nova.compute.manager Instance started\n",

        "Invalid log message\n",

        "\n",

        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 UNKNOWN nova.compute.manager Test message\n"
    ]

    test_file.write_text(
        "".join(test_logs),
        encoding="utf-8"
    )

    results = batch_predict(test_file)

    assert len(results) == 1, "Invalid log handling failed"

    print("\nInvalid log handling test passed!")