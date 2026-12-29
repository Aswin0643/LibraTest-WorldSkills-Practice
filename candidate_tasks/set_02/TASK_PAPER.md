# Candidate Task Paper — Set 02: Administration, Files and Regression
**Practice simulation only; not an official WorldSkills paper.** Duration: 4 hours. Candidate number: 02.

## Scenario
Validate administrative catalogue maintenance, member access and file services in LibraTest. Work independently and preserve reproducible evidence.

## Task A — Test design (45 minutes)
Create at least 25 cases for administrator/member permissions, duplicate ISBN, zero copies, pagination, issue constraints, repeated return, reservation, upload size/type and download authorization. Include a risk-based test approach, boundary values, state transitions and a regression suite.

## Task B — API testing (75 minutes)
Create `Module_A2_[candidate]` with `Key Interface Testing` and `Scenario Testing`. Validate authentication, member creation/list, book CRUD, issue/return, reservation and file upload/download. Add assertions for response codes, required fields, data types, exact business values, headers, content type, file size and unauthorized/forbidden responses. Correlate book, loan and file IDs; avoid hard-coded dynamic IDs.

## Task C — File and regression scenario (30 minutes)
Authenticate → upload a supported PNG/PDF → validate returned metadata → download using file ID → compare downloaded bytes/size → reject unsupported extension. Rerun catalogue and loan regression tests after the file workflow.

## Task D — Performance testing (60 minutes)
Design separate Thread Groups for book list/search, authenticated issue/return and file download. Use CSV-driven data where appropriate, extract dynamic IDs/tokens, apply assertions and pacing, generate per-scenario JTL and HTML dashboards. Explain saturation, throughput, error rate and percentile trends.

## Task E — Selenium (50 minutes)
Use Page Object Model to validate login, search, issue, return, reservation and administrator-visible catalogue changes. Include data-driven tests, explicit waits, screenshots on failure and a regression execution report.

## Submission
Use `submission/02/` and the same evidence structure described in its README. Never submit credentials or private tokens.
