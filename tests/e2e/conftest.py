import pytest
from playwright.sync_api import expect

expect.set_options(timeout=20_000)


@pytest.fixture(scope="session")
def base_url(settings) -> str:
    return settings.url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "ignore_https_errors": True,
        "viewport": {"width": 1440, "height": 900},
    }
