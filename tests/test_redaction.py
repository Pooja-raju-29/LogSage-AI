from logsage_ai.investigation.redaction import (
    redact_sensitive_data
)


USER_ID = "113d3a99c3da401fbd62cc2caa5b96d2"

PROJECT_ID = "abcdef1234567890abcdef1234567890"


# Test 1: IP address redaction
def test_ip_redaction():

    text = "Connection received from 10.11.10.1"

    result = redact_sensitive_data(text)

    assert result == "Connection received from [REDACTED_IP]"


# Test 2: Multiple IP addresses
def test_multiple_ip_addresses():

    text = "Connection from 192.168.1.1 to 10.0.0.2"

    result = redact_sensitive_data(text)

    assert result == (
        "Connection from [REDACTED_IP] to [REDACTED_IP]"
    )


# Test 3: Identifier redaction
def test_identifier_redaction():

    text = f"User {USER_ID} logged in"

    result = redact_sensitive_data(text)

    assert result == "User ENTITY_1 logged in"


# Test 4: Repeated identifier
def test_repeated_identifier():

    text = f"User {USER_ID} accessed server. User {USER_ID} logged out"

    result = redact_sensitive_data(text)

    assert result == (
        "User ENTITY_1 accessed server. User ENTITY_1 logged out"
    )


# Test 5: Different identifiers
def test_different_identifiers():

    text = f"User {USER_ID} accessed project {PROJECT_ID}"

    result = redact_sensitive_data(text)

    assert result == "User ENTITY_1 accessed project ENTITY_2"


# Test 6: Combined IP and identifier redaction
def test_combined_redaction():

    text = f"User {USER_ID} connected from 10.11.10.1"

    result = redact_sensitive_data(text)

    assert result == (
        "User ENTITY_1 connected from [REDACTED_IP]"
    )


# Test 7: Non-sensitive content remains unchanged
def test_normal_content():

    text = "Instance spawned successfully"

    result = redact_sensitive_data(text)

    assert result == text


# Test 8: Preserve VM and request IDs
def test_preserve_correlation_ids():

    text = (
        "req-c26a7d54-55ab-412e-947f-421a2cb934fc "
        "[instance: 3edec1e4-9678-4a3a-a21b-a145a4ee5e61]"
    )

    result = redact_sensitive_data(text)

    assert result == text


# Test 9: Empty input
def test_empty_input():

    assert redact_sensitive_data("") == ""