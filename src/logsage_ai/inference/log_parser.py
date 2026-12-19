def parse_log(raw_log):

    # Remove trailing line-ending characters
    raw_log = raw_log.rstrip("\r\n")

    # 1. Split the raw log into fields
    parts = raw_log.split(maxsplit=6)

    # 2. Validate log format
    if len(parts) < 6:
        raise ValueError("Invalid log format")

    # 3. Extract log fields
    parsed_log = {
        "Date": parts[1],
        "Time": parts[2],
        "LogLevel": parts[4],
        "Component": parts[5],
        "Content": parts[6] if len(parts) > 6 else ""
    }

    return parsed_log


# Test log parsing
if __name__ == "__main__":

    raw_log = (
        "nova-api.log.1 2017-05-14 21:08:42.508 "
        "25746 ERROR nova.compute.manager "
        "Instance failed to start"
    )

    result = parse_log(raw_log)

    for key, value in result.items():
        print(f"{key}: {value}")