# AI Support Agent Dashboard

## Project Overview
An AI Support Agent Dashboard for research, drafting, review, and CRM workflow management.

## Features
- Customer CSV upload
- File size and record limit validation
- Cost monitoring
- AI draft generation
- Draft approval and rejection
- CRM workflow
- Prompt injection detection and blocking
- Audit trail logging

## Project Structure
- app/ - Application code
- data/ - Customer CSV files
- static/ - CSS files
- templates/ - HTML pages
- tests/ - Pytest test cases
- agent_demo.db - SQLite database
- requirements.txt - Dependencies

## Installation

Install dependencies:

bash
pip install -r requirements.txt


## Run Application

bash
python -m app.app


Open browser:

http://127.0.0.1:5000

## Run Tests

bash
python -m pytest -v


## Test Results

All 5 tests passed:
- Health endpoint
- Homepage
- Invalid file upload
- CRM page
- Audit page

| Test Case | Status |
|---|---|
| Health Endpoint | PASSED |
| Homepage | PASSED |
| Invalid File Upload | PASSED |
| CRM Page | PASSED |
| Audit Page | PASSED |

*Total Tests:* 5
*Code Coverage:* 44%

## Security
The application includes prompt injection detection, request blocking, and audit logging.

## Technology Stack
- Python
- Flask
- SQLite
- HTML
- CSS
- Pytest

## Architecture

1. Customer CSV is uploaded through the Flask dashboard.
2. Uploaded data is validated for file size and record limits.
3. Customer information is processed and stored using SQLite.
4. The AI agent performs research and generates draft responses.
5. Drafts are reviewed and approved or rejected by the user.
6. Approved drafts create CRM customer entries.
7. All important actions are recorded in the audit trail.
8. Prompt injection attempts are detected and blocked.
9. Cost monitoring prevents draft generation when the limit is reached.