import pytest

from logsage_ai.inference.log_parser import parse_log


# Test 1: Valid log
def test_valid_log():

    raw_log = (
        "nova-api.log 2017-05-14 19:39:01.445 "
        "25746 INFO nova.osapi_compute.wsgi.server "
        "Server request completed"
    )

    result = parse_log(raw_log)

    assert result["Date"] == "2017-05-14"
    assert result["Time"] == "19:39:01.445"
    assert result["LogLevel"] == "INFO"
    assert result["Component"] == "nova.osapi_compute.wsgi.server"
    assert result["Content"] == "Server request completed"


# Test 2: Error log
def test_error_log():

    raw_log = (
        "nova-compute.log 2017-05-14 21:30:00.000 "
        "25746 ERROR nova.compute.manager "
        "Instance failed to start"
    )

    result = parse_log(raw_log)

    assert result["LogLevel"] == "ERROR"
    assert result["Content"] == "Instance failed to start"


# Test 3: Invalid log format
def test_invalid_log():

    with pytest.raises(ValueError, match="Invalid log format"):
        parse_log("Invalid log message")


# Test 4: Empty log
def test_empty_log():

    with pytest.raises(ValueError, match="Invalid log format"):
        parse_log("")


# Test 5: Missing log content
def test_missing_content():

    raw_log = (
        "nova-api.log 2017-05-14 19:39:01.445 "
        "25746 INFO nova.compute.manager"
    )

    result = parse_log(raw_log)

    assert result["Content"] == ""