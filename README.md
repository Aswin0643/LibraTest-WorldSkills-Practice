# LibraTest v2 — WorldSkills-style Mock Competition Environment

A practice System Under Test plus candidate task sets for test design, Postman/Newman, Apache JMeter and Selenium/Pytest. This is an independent training simulator, **not an official WorldSkills product or assessment paper**.

## Run locally

**Python 3.11+**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open `http://localhost:8000`, Swagger at `/docs`, health at `/health`.

**Docker**
```bash
docker compose up --build
```

Demo accounts: `admin@libratest.local` / `Admin@123`; `member@libratest.local` / `Member@123`. Change demo credentials before any public deployment. Database and uploaded files live under `data/`.

## Candidate workflow
1. Choose one task paper in `candidate_tasks/set_01/` or `set_02/`.
2. Read only the candidate paper and use the app as the system under test.
3. Create work in `submission/[candidate-number]/`.
4. Export Postman collection/environment; run Newman and save reports.
5. Build JMeter scenarios; run in GUI for debugging, then CLI for load; save JTL and HTML dashboards.
6. Run Selenium/Pytest; keep source, logs and evidence.
7. Submit a final test summary and defect log.

## Testing tools
Postman collection/environment: `postman/`. JMeter starter plan: `jmeter/LibraTest_Baseline.jmx`. Selenium POM starter: `ui_tests/`. Task sets: `candidate_tasks/`. Submission templates: `submission/`.

Example commands:
```bash
newman run postman/LibraTest_Module_A.postman_collection.json -e postman/LibraTest_Local.postman_environment.json --reporters cli,json,htmlextra --reporter-json-export submission/01/postman/newman.json
jmeter -n -t jmeter/LibraTest_Baseline.jmx -l submission/01/jmeter/results/baseline.jtl -e -o submission/01/jmeter/reports/baseline
pytest -v ui_tests/tests
```
Install `newman-reporter-htmlextra` for the HTML reporter. JMeter report output folder must be empty before generating a new dashboard.

## Publish online
Push the repository to GitHub `main` to make source, task papers and submissions visible. The interactive app needs a backend, so **GitHub Pages alone cannot host this FastAPI application**. Use the included `render.yaml` with Render (or deploy the Dockerfile to another container host) for a live app. Keep candidate submissions in separate folders/branches or private repositories if they must not be visible to other candidates.

For Render: create a new Blueprint from the GitHub repository and deploy `render.yaml`. The service uses a persistent disk for SQLite and uploaded files. For real competition use, configure secure secrets, change demo passwords, add HTTPS and rate limits, and use isolated databases per candidate.

## Important limits
- This is a starter mock environment, not an official WorldSkills simulator.
- JMeter baseline plan is a starter workload; candidates must implement full smoke/baseline/load/stress/spike profiles and scenario-specific reports.
- Public deployment shares one database among users unless you create separate instances. Do not use real personal data or run aggressive load tests against a shared public instance.
- Examiner-only scoring and defect suggestions are intentionally excluded from this public candidate repository. Keep the examiner guide in a separate private location.
