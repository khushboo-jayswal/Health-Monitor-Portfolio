"""Streamlit dashboard for the Cloud Service Health Monitor."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from database import init_db, load_history, save_check
from monitor import check_endpoint

BASE_DIR = Path(__file__).resolve().parent
TARGETS_FILE = BASE_DIR / "targets.json"


@st.cache_data(ttl=30, show_spinner=False)
def load_targets() -> list[dict]:
    """Load endpoint definitions from targets.json."""
    with TARGETS_FILE.open("r", encoding="utf-8") as file:
        targets = json.load(file)
    if not isinstance(targets, list):
        raise ValueError("targets.json must contain a list of endpoint objects.")
    return targets


def run_checks(targets: list[dict], timeout_seconds: int) -> None:
    """Check each configured endpoint and save its result."""
    progress = st.progress(0, text="Checking configured endpoints...")
    total = len(targets)
    for index, target in enumerate(targets, start=1):
        result = check_endpoint(target, timeout_seconds=timeout_seconds)
        save_check(result)
        progress.progress(index / total, text=f"Checked {index} of {total} endpoints")
    progress.empty()


def main() -> None:
    st.set_page_config(
        page_title="Cloud Service Health Monitor",
        page_icon="☁️",
        layout="wide",
    )
    init_db()

    st.title("☁️ Cloud Service Health Monitor")
    st.caption(
        "Monitor public HTTP/HTTPS endpoints, response times and recent service health."
    )

    try:
        targets = load_targets()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        st.error(f"Could not read targets.json: {exc}")
        st.stop()

    if not targets:
        st.warning("Add at least one endpoint to targets.json, then refresh this page.")
        st.stop()

    with st.sidebar:
        st.header("Monitoring settings")
        timeout_seconds = st.slider(
            "Request timeout (seconds)", min_value=2, max_value=20, value=5
        )
        automatic_checks = st.toggle(
            "Auto-check while this page is open", value=False
        )
        st.caption(
            "When enabled, this active browser session checks endpoints every 60 seconds."
        )
        st.caption("Edit targets.json in GitHub to add or remove monitored endpoints.")

    run_every = "60s" if automatic_checks else None

    @st.fragment(run_every=run_every)
    def monitoring_panel() -> None:
        if automatic_checks:
            run_checks(targets, timeout_seconds)
            st.caption("Automatic check completed. Next check in 60 seconds.")

        if st.button("Check all endpoints now", type="primary"):
            run_checks(targets, timeout_seconds)
            st.rerun(scope="fragment")

        history = load_history(limit=1000)
        if history.empty:
            st.info("No monitoring history yet. Select 'Check all endpoints now' to begin.")
            return

        history["checked_at"] = pd.to_datetime(
            history["checked_at"], utc=True, errors="coerce"
        )
        latest = (
            history.sort_values("checked_at")
            .drop_duplicates(subset=["endpoint_name"], keep="last")
            .copy()
        )

        checked_count = len(latest)
        available = int(latest["status"].eq("UP").sum())
        down = int(latest["status"].eq("DOWN").sum())
        not_checked = max(len(targets) - checked_count, 0)
        availability = available / checked_count * 100 if checked_count else 0
        response_values = latest["response_time_ms"].dropna()
        average_response = response_values.mean() if not response_values.empty else None

        metric1, metric2, metric3, metric4 = st.columns(4)
        metric1.metric("Configured endpoints", len(targets))
        metric2.metric("Available", available)
        metric3.metric("Down", down)
        metric4.metric("Latest availability", f"{availability:.1f}%")

        if not_checked:
            st.info(f"{not_checked} configured endpoint(s) have not been checked yet.")
        if down:
            st.error(f"{down} endpoint(s) failed their latest check. Review the results below.")
        elif available == len(targets):
            st.success("All configured endpoints have passed their latest checks.")

        st.subheader("Latest endpoint status")
        display_columns = [
            "endpoint_name",
            "url",
            "status",
            "http_status",
            "response_time_ms",
            "checked_at",
            "error",
        ]
        st.dataframe(
            latest[display_columns].sort_values("endpoint_name", ignore_index=True),
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Response-time history")
        chart_data = history.dropna(subset=["response_time_ms"]).copy()
        if chart_data.empty:
            st.caption("The chart appears after at least one successful endpoint check.")
        else:
            chart_data = chart_data.sort_values("checked_at")
            chart_data = chart_data.pivot_table(
                index="checked_at",
                columns="endpoint_name",
                values="response_time_ms",
                aggfunc="last",
            )
            st.line_chart(chart_data, y_label="Response time (ms)")

        st.subheader("Recent check history")
        st.dataframe(
            history[display_columns].head(100),
            use_container_width=True,
            hide_index=True,
        )

        if average_response is not None:
            st.caption(
                "Average response time across the latest checked endpoints: "
                f"{average_response:.2f} ms"
            )

    monitoring_panel()

    st.divider()
    st.caption(
        "Project scope: this version checks configured public HTTP/HTTPS endpoints. "
        "It does not yet inspect private networks, VM CPU/memory, firewalls or device telemetry. "
        "SQLite history is local and may reset when the hosted app restarts."
    )


if __name__ == "__main__":
    main()
