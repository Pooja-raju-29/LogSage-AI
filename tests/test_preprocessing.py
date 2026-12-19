import pytest
import pandas as pd

from sklearn.preprocessing import OneHotEncoder
from logsage_ai.inference.preprocessing import prepare_features


# Create a test encoder
@pytest.fixture
def encoder():

    df = pd.DataFrame({
        "Component": [
            "nova.compute.manager",
            "nova.virt.libvirt.driver"
        ]
    })

    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    )

    encoder.fit(df)

    return encoder


# Test 1: Log level encoding
@pytest.mark.parametrize("level, expected", [
    ("DEBUG", 0),
    ("INFO", 0),
    ("WARNING", 1),
    ("WARN", 1),
    ("ERROR", 2),
    ("CRITICAL", 3)
])
def test_log_level_encoding(encoder, level, expected):

    result = prepare_features(
        level,
        "nova.compute.manager",
        "Server started",
        encoder
    )

    assert result["LogLevel_Encoded"].iloc[0] == expected


# Test 2: Message length
def test_message_length(encoder):

    content = "Server started"

    result = prepare_features(
        "INFO",
        "nova.compute.manager",
        content,
        encoder
    )

    assert result["MessageLength"].iloc[0] == len(content)


# Test 3: Missing content
def test_missing_content(encoder):

    result = prepare_features(
        "INFO",
        "nova.compute.manager",
        None,
        encoder
    )

    assert result["MessageLength"].iloc[0] == 0


# Test 4: Component encoding
def test_component_encoding(encoder):

    result = prepare_features(
        "INFO",
        "nova.compute.manager",
        "Server started",
        encoder
    )

    assert result["Component_nova.compute.manager"].iloc[0] == 1
    assert result["Component_nova.virt.libvirt.driver"].iloc[0] == 0


# Test 5: Unknown component
def test_unknown_component(encoder):

    result = prepare_features(
        "INFO",
        "unknown.component",
        "Server started",
        encoder
    )

    assert result["Component_nova.compute.manager"].iloc[0] == 0
    assert result["Component_nova.virt.libvirt.driver"].iloc[0] == 0


# Test 6: Unsupported log level
def test_unsupported_log_level(encoder):

    with pytest.raises(ValueError, match="Unsupported log level"):

        prepare_features(
            "INVALID",
            "nova.compute.manager",
            "Server started",
            encoder
        )


# Test 7: Feature shape and column order
def test_feature_shape(encoder):

    result = prepare_features(
        "INFO",
        "nova.compute.manager",
        "Server started",
        encoder
    )

    assert result.shape == (1, 4)

    assert result.columns.tolist() == [
        "LogLevel_Encoded",
        "MessageLength",
        "Component_nova.compute.manager",
        "Component_nova.virt.libvirt.driver"
    ]