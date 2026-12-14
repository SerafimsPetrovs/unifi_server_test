# UniFi OS Server tests

Two tests that cover the same scenario, one with the REST API and one in the browser:

1. Log in to UniFi OS Server with a UI account and MFA
2. Create a new local user
3. Log out
4. Log in as the new local user

Tested with UniFi OS Server 6.0.24 and Python 3.13 on Windows 10.

## Before you start

You need a running UniFi OS Server that is set up with a UI account. The account must use
an authenticator app as its primary MFA method. Save the text key shown next to the QR code,
the tests use it to generate MFA codes.

## Setup

```
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

Copy `.env.example` to `.env` and fill in your values.

## Run tests

```
pytest                  # all tests
pytest -m api           # only API
pytest -m e2e           # only browser
pytest -m e2e --headed  # show the browser
```

## Reports

After each run open `reports/report.html`. It has the steps of each test, and a screenshot
if a browser test failed.

Failed browser tests also save a Playwright trace in `test-results`. To open it:

```
playwright show-trace test-results/<test name>/trace.zip
```

## Project structure

```
api/client.py    REST API client
pages/           page objects for the browser test
tests/           tests and fixtures
config.py        reads settings from .env
mfa.py           generates MFA codes
models.py        test user data
```

To add a test, use the `new_user` fixture. It gives you random user data and deletes the user
after the test.

## Notes

- Each MFA code works only once, so a test can wait up to 30 seconds for a new one.
- Too many logins give a `429` error. Wait before the next run, it can take up to 40 minutes.
- The API for creating users is not documented. I took the requests from the web UI, so they may
  change in new versions.

I used Claude Code as a helper for this task.

Thanks for the task, I enjoyed working on it!
