# Cloud Service Health Monitor

A Python and Streamlit portfolio project that checks public HTTP/HTTPS endpoints, records availability and response-time history, and presents the results in an interactive dashboard.

**Live dashboard:** https://healthmonitordevice.streamlit.app/

## Features

- Manual health checks for configured endpoints.
- Optional 60-second checks while the dashboard browser session remains open.
- HTTP status code, response time and availability results.
- SQLite storage for recent check history.
- Interactive response-time history chart.
- Request timeouts and clear error handling.
- Unit tests for successful responses, server errors, timeouts and invalid URLs.
- GitHub Actions workflow to run tests on pushes and pull requests.

## Architecture

```text
targets.json
    |
    v
monitor.py  ---- HTTP/HTTPS requests
    |
    v
database.py ---- SQLite history
    |
    v
app.py / streamlit_app.py
    |
    v
Streamlit dashboard
```

## Run locally or in GitHub Codespaces

This repository uses `uv` and the committed `uv.lock` file. The Codespaces devcontainer is already configured to install dependencies and forward port 8501.

If you are using a local machine, install `uv` first:

```bash
pip install uv
```

Install the locked dependencies:

```bash
uv sync --locked
```

Run the dashboard using the same entry point as Streamlit Community Cloud:

```bash
uv run streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

Open http://localhost:8501 locally. In Codespaces, open the forwarded port 8501 from the **Ports** panel.

## Configure endpoints

Edit `targets.json`:

```json
[
  {
    "name": "Example Website",
    "url": "https://example.com",
    "category": "Public demo"
  }
]
```

Only configure public services that you own or are authorised to monitor. Use valid HTTP or HTTPS URLs. Do not add internal network addresses or secrets.

## Run tests

```bash
uv run python -m unittest discover -s tests -v
```

The tests mock HTTP responses, so they do not depend on external websites being online.

## Deploy on Streamlit Community Cloud

The existing app entry point is kept as `streamlit_app.py` so the current Community Cloud app configuration does not need a different filename.

1. Connect the GitHub repository `khushboo-jayswal/Health-Monitor-Portfolio` to Streamlit Community Cloud.
2. Confirm the branch is `main` and the main file is `streamlit_app.py`.
3. Keep the Python version consistent with the repository's `.python-version` and `pyproject.toml` (Python 3.14).
4. Deploy or reboot the app after the repository changes are committed.

Community Cloud detects `uv.lock` first, so this project intentionally uses the existing uv dependency setup rather than adding a second dependency file.

## Data persistence note

The dashboard uses SQLite for portfolio demonstration. On Streamlit Community Cloud, local files can be lost when the app container is restarted or replaced. For durable production history, use a managed database such as Azure SQL Database or Azure Storage.

## Scope and limitations

This version monitors public HTTP/HTTPS endpoints. It does not currently collect private network telemetry, virtual-machine CPU or memory metrics, firewall status, or network-device metrics. Azure Monitor integration and alert notifications are possible future enhancements.

## Technologies

Python, Streamlit, Requests, Pandas, SQLite, uv, GitHub Actions and GitHub Codespaces.
