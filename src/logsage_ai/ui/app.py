
import streamlit as st
import requests
import pandas as pd
import os

from logsage_ai.ui.evidence_preparation import prepare_investigation_data


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


# 1. Error handling
def handle_api_error(error):

    if isinstance(error, requests.exceptions.Timeout):
        st.error("Request timed out. Please try again.")

    elif isinstance(error, requests.exceptions.ConnectionError):
        st.error("Cannot connect to the backend. Check if FastAPI is running.")

    elif isinstance(error, requests.exceptions.HTTPError):

        try:
            detail = error.response.json().get(
                "detail", "API request failed."
            )
            st.error(detail)

        except ValueError:
            st.error("Server error. Please try again later.")

    else:
        st.error("Request failed. Please try again.")


# 2. Page configuration
st.set_page_config(
    page_title="LogSage AI",
    layout="wide"
)

st.title("LogSage AI")
st.subheader("Intelligent Incident Investigation Assistant")


# 3. File upload
uploaded_file = st.file_uploader(
    "Upload OpenStack log file",
    type=["log"]
)


# 4. Prediction API
if uploaded_file is not None:

    if st.button("Analyze Logs"):

        st.session_state.pop("results", None)
        st.session_state.pop("report", None)

        with st.spinner("Analyzing logs..."):

            try:
                response = requests.post(
                    f"{API_URL}/predict",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue()
                        )
                    },
                    timeout=120
                )

                response.raise_for_status()

                st.session_state["results"] = response.json()

            except requests.RequestException as error:
                handle_api_error(error)


# 5. Display prediction results
if "results" in st.session_state:

    results = st.session_state["results"]

    st.subheader("Prediction Summary")
    st.caption(f"Analyzed file: {results['filename']}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Valid Logs",
        results["total_valid_logs"]
    )

    col2.metric(
        "Suspicious Logs",
        results["suspicious_logs"]
    )

    col3.metric(
        "Not Flagged",
        results["not_flagged_logs"]
    )

    df = pd.DataFrame(results["predictions"])

    suspicious_logs = df[df["Prediction"] == 1]

    # 6. Choose log view
    log_view = st.radio(
        "Select log view",
        ["Suspicious Logs", "All Logs"],
        horizontal=True
    )

    if log_view == "Suspicious Logs":
        displayed_logs = suspicious_logs
    else:
        displayed_logs = df

    st.subheader(log_view)

    st.caption(f"Displaying {len(displayed_logs)} logs")

    st.dataframe(
        displayed_logs[
            ["Date", "Time", "LogLevel",
             "Component", "Content",
             "Prediction", "Anomaly_Score"]
        ]
    )

    # 7. Select log for investigation
    if displayed_logs.empty:

        st.info("No logs available in the selected view.")

    else:

        st.subheader("Incident Investigation")

        selected_id = st.selectbox(
            "Select a log ID",
            displayed_logs.index.tolist()
        )

        selected_log = df.loc[selected_id]

        st.write("Component:", selected_log["Component"])
        st.write("Log Level:", selected_log["LogLevel"])
        st.write("Anomaly Score:", selected_log["Anomaly_Score"])
        st.write("Log Message:", selected_log["Content"])

        # Display ML screening status
        if selected_log["Prediction"] == 1:

            st.warning("ML Status: Flagged as suspicious")

        else:

            st.info(
                "ML Status: Not flagged. "
                "Manual investigation is available."
            )

        # 8. Investigation API
        if st.button("Investigate Selected Log"):

            st.session_state.pop("report", None)

            with st.spinner("Investigating selected log..."):

                try:
                    payload = prepare_investigation_data(
                        df,
                        selected_id
                    )

                    response = requests.post(
                        f"{API_URL}/investigate",
                        json=payload,
                        timeout=120
                    )

                    response.raise_for_status()

                    st.session_state["report"] = response.json()

                except requests.RequestException as error:
                    handle_api_error(error)

                except ValueError as error:
                    st.error(str(error))

        # 9. Display investigation report
        saved_report = st.session_state.get("report")

        if saved_report and saved_report["log_id"] == selected_id:

            report = saved_report["report"]

            st.subheader("AI Investigation Report")

            for field, value in report.items():

                st.markdown(
                    f"**{field.replace('_', ' ').title()}**"
                )

                if isinstance(value, list):

                    for item in value:
                        st.write(f"- {item}")

                else:
                    st.write(value)
