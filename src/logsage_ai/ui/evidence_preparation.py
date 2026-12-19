import pandas as pd


def prepare_investigation_data(df, selected_id, window_seconds=30):

    df = df.copy()

    df["Timestamp"] = pd.to_datetime(
        df["Date"] + " " + df["Time"],
        errors="coerce"
    )

    event_time = df.loc[selected_id, "Timestamp"]

    if pd.isna(event_time):
        raise ValueError("Invalid selected log timestamp")

    start_time = event_time - pd.Timedelta(seconds=window_seconds)
    end_time = event_time + pd.Timedelta(seconds=window_seconds)

    evidence = df[
        (df["Timestamp"] >= start_time) &
        (df["Timestamp"] <= end_time)
    ].copy()

    # Find the selected log's position in the smaller dataset
    new_log_id = int(evidence.index.get_loc(selected_id))

    # Preserve original log IDs for evidence references
    evidence["Original_Log_ID"] = evidence.index

    # Remove Timestamp because FastAPI recreates it
    evidence = evidence.drop(columns=["Timestamp"])

    return {
        "predictions": evidence.to_dict(orient="records"),
        "log_id": new_log_id
    }