# Cloud Service Health Monitor

A Python and Streamlit application that checks the availability of configured public HTTP/HTTPS endpoints, records response times and status history in SQLite, and displays current service health in an interactive dashboard.

## Live application

**Azure App Service:** [Open the Cloud Service Health Monitor](https://health-monitor-crcydxgvane0hyck.austriaeast-01.azurewebsites.net/)

**Health-check endpoint:** [Azure Streamlit health endpoint](https://health-monitor-crcydxgvane0hyck.austriaeast-01.azurewebsites.net/_stcore/health)

**Source code:** [GitHub repository](https://github.com/khushboo-jayswal/Health-Monitor-Portfolio)

## Project features

- **Endpoint monitoring:** Send HTTP/HTTPS requests to endpoints configured in `targets.json`.
- **Availability checks:** Record whether each endpoint is up or down and capture its HTTP status code.
- **Response-time tracking:** Measure request response time in milliseconds.
- **Interactive dashboard:** Review configured endpoint counts, latest availability, endpoint status and recent check history.
- **Historical view:** Store check results in SQLite and visualise response-time history.
- **Manual and periodic checks:** Run checks on demand or enable 60-second checks while the dashboard page remains open.
- **Error handling:** Handle request timeouts, invalid URLs and unsuccessful HTTP responses.
- **Automated tests:** Use Python unit tests and a GitHub Actions workflow to validate monitoring behaviour.

## Dashboard workflow

1. Endpoint names, URLs and categories are loaded from `targets.json`.
2. `monitor.py` sends HTTP/HTTPS requests and records each result.
3. `database.py` saves and retrieves monitoring history in SQLite.
4. `app.py` calculates the latest endpoint summary and builds the Streamlit dashboard.
5. `streamlit_app.py` is the application entry point.
6. `startup.sh` starts Streamlit on the port used by Azure App Service.

```text
targets.json
    |
    v
monitor.py  ---- HTTP/HTTPS checks
    |
    v
database.py ---- SQLite monitoring history
    |
    v
app.py / streamlit_app.py
    |
    v
Streamlit dashboard on Azure App Service
```

## Technology stack

| Area | Tools |
|---|---|
| Programming language | Python 3.12 |
| Dashboard | Streamlit |
| HTTP monitoring | Requests |
| Data processing | Pandas |
| Monitoring history | SQLite |
| Testing | Python unittest |
| CI automation | GitHub Actions |
| Cloud hosting | Microsoft Azure App Service (Linux) |
| Source control | Git and GitHub |

## Run locally

The project uses `requirements.txt` and Python 3.12.

1. Clone the repository:

   ```bash
   git clone https://github.com/khushboo-jayswal/Health-Monitor-Portfolio.git
   cd Health-Monitor-Portfolio
   ```

2. Create and activate a virtual environment:

   **macOS / Linux**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

   **Windows PowerShell**
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run streamlit_app.py
   ```

5. Open the local address shown by Streamlit, normally [http://localhost:8501](http://localhost:8501).

## Configure monitored endpoints

Edit `targets.json` to add, remove or rename endpoints. Each item contains a display name, URL and category.

```json
[
  {
    "name": "Example Website",
    "url": "https://example.com",
    "category": "Public demo"
  }
]
```

Only add public services that you own or are authorised to monitor. Use valid HTTP or HTTPS URLs. Do not add credentials, secrets or private network addresses to this file.

The default configuration includes the Azure-hosted application's Streamlit health endpoint, GitHub and an example public website.

## Run the tests

Install the project dependencies, then run:

```bash
python -m unittest discover -s tests -v
```

The monitoring tests mock HTTP responses, so they do not rely on external websites being available.

GitHub Actions runs the same test suite on pushes to `main` and on pull requests targeting `main`.

## Azure App Service deployment

The application is deployed to **Azure App Service on Linux**, using Python 3.12 and the Free F1 App Service plan.

The deployment configuration uses:

- `startup.sh` as the startup script.
- Streamlit listening on `0.0.0.0:8000`.
- The App Service build setting `SCM_DO_BUILD_DURING_DEPLOYMENT=true`.
- ZIP deployment from the repository source.

The following commands show the ZIP deployment workflow used from Azure Cloud Shell after cloning the repository:

```bash
git archive --format=zip --output="$HOME/health-monitor.zip" HEAD

az webapp deploy \
  --name Health-monitor \
  --resource-group rg-health-monitor \
  --src-path "$HOME/health-monitor.zip" \
  --type zip
```

The App Service startup command is configured as:

```bash
bash startup.sh
```

After deployment, open the [Azure dashboard](https://health-monitor-crcydxgvane0hyck.austriaeast-01.azurewebsites.net/).

## Project structure

```text
.
├── app.py                         # Dashboard layout and monitoring views
├── streamlit_app.py               # Streamlit application entry point
├── monitor.py                     # HTTP/HTTPS endpoint checks
├── database.py                    # SQLite persistence and history queries
├── targets.json                   # Configured monitoring targets
├── startup.sh                     # Azure App Service startup command
├── requirements.txt               # Python dependencies
├── tests/
│   └── test_monitor.py             # Unit tests for endpoint checks
└── .github/
    └── workflows/
        └── health-monitor-tests.yml # GitHub Actions test workflow
```

## Scope and limitations

This portfolio project focuses on availability and response-time checks for configured public HTTP/HTTPS endpoints. It does not currently collect virtual-machine CPU or memory metrics, private-network telemetry, firewall status or network-device metrics.

Automatic checks run only while the dashboard page is open in an active browser session; this is not a continuously running background monitoring service. SQLite is used for demonstration and local history. A managed database and a separate scheduled monitoring service would be more appropriate for durable, production-scale monitoring.

## Possible future improvements

- Alert notifications when an endpoint becomes unavailable.
- A scheduled background worker that runs independently of an open dashboard.
- Longer-term uptime and response-time reporting.
- A managed database for durable monitoring history.
- Integration with Azure Monitor and other cloud monitoring services.
