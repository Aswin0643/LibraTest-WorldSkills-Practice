# Candidate Task Paper — Set 01: Library Core Operations
**Practice simulation only; not an official WorldSkills paper.** Duration: 4 hours. Candidate number: 01.

## Scenario
You are assigned to validate LibraTest, a library platform used by members and administrators. Use the local application at `http://localhost:8000` and API contract at `/docs`.

## General demands
1. Create a Postman collection named `Module_A_[candidate]` with `Single Interface Testing` and `Scenario Testing` folders.
2. Keep environment-specific values in environment variables; keep generated business identifiers correlated from responses.
3. Save representative response examples where applicable. Do not save binary image/file responses as JSON examples.
4. Use meaningful request names and add positive, negative, boundary and business-rule assertions.
5. Submit all work in `submission/[candidate]/`; include screenshots and concise conclusions.
6. JMeter file paths must be relative to the project root. Generate JTL and HTML dashboard outputs.

## Task A — Test design (45 minutes)
Prepare a test plan and at least 25 test cases covering login, catalogue search, book creation, issue/return, reservations and file handling. Apply equivalence partitioning, boundary-value analysis, state transition and error guessing. Include preconditions, test data, steps, expected/actual result, status and defect reference. Identify regression candidates.

## Task B — Postman interface testing (75 minutes)
Build single-interface requests for health, login, current user, list/search books, create/get/update/delete book, issue, return, reserve, member creation, file upload and download. Validate status, headers, schema/types, business values, authorization and response time. Include invalid credentials, duplicate ISBN, invalid book ID, missing bearer token, unsupported file extension and oversized upload.

## Task C — Scenario testing (30 minutes)
Automate the end-to-end sequence: authenticate → create a book → retrieve it → issue it → verify available count decreases → return it → verify available count is restored. Extract and reuse all generated IDs. Add a regression folder and Newman run instructions.

## Task D — Performance testing (60 minutes)
Create Smoke (1 user), Baseline (10 users), Load (25 users), Stress (step up to 75 users) and Spike (sudden ramp) profiles for catalogue browsing. Include health check, list books, search books and assertions. Use timers/pacing, report average, median, p90/p95/p99, throughput and error percentage. Do not claim an SLA unless you define and justify one. Save JTL and HTML reports.

## Task E — Selenium functional automation (50 minutes)
Create a Python/Pytest project using Page Object Model. Automate dashboard load, valid/invalid login, catalogue search, issue/return flow, reservation and regression checks. Use explicit waits, stable locators, reusable fixtures and readable assertions. Generate an execution report and capture evidence.

## Submission
See `submission/01/README.md`. Include test design, Postman collection/environment, Newman output, JMeter JMX/JTL/HTML, Selenium source/results, screenshots, defect log and final test summary.
