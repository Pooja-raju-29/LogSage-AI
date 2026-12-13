import re


def redact_sensitive_data(text):

    # Replace IP addresses
    text = re.sub(
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        "[REDACTED_IP]",
        text
    )

    # Replace user and project identifiers
    identifiers = {}

    def replace_id(match):

        value = match.group(0)

        if value not in identifiers:
            identifiers[value] = f"ENTITY_{len(identifiers) + 1}"

        return identifiers[value]

    text = re.sub(
        r"\b[0-9a-fA-F]{32}\b",
        replace_id,
        text
    )

    return text


if __name__ == "__main__":

    sample = (
        "User 113d3a99c3da401fbd62cc2caa5b96d2 "
        "connected from 10.11.10.1"
    )

    print("Original:", sample)
    print("Redacted:", redact_sensitive_data(sample))