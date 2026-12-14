import base64

import pytest
import pytest_html

from api.client import UosClient
from config import Settings, load_settings
from models import random_user


@pytest.fixture(scope="session")
def settings() -> Settings:
    try:
        return load_settings()
    except ValueError as error:
        pytest.exit(str(error), returncode=1)


@pytest.fixture(scope="session")
def admin(settings):
    # only for cleanup
    client = UosClient(settings.url)
    client.login(settings.username, settings.password, settings.totp_secret)
    yield client
    client.logout()


@pytest.fixture
def new_user(admin):
    user = random_user()
    yield user

    # may not exist if the test failed early
    created = admin.find_user(user.username)
    if created:
        admin.delete_user(created["unique_id"])


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # add screenshot to the report
    outcome = yield
    report = outcome.get_result()
    page = item.funcargs.get("page")
    if report.when == "call" and report.failed and page:
        screenshot = base64.b64encode(page.screenshot()).decode()
        report.extras = getattr(report, "extras", []) + [pytest_html.extras.png(screenshot)]
