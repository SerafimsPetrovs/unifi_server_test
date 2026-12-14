import pytest

from api.client import UosClient


@pytest.fixture
def api(settings) -> UosClient:
    return UosClient(settings.url)


@pytest.mark.api
def test_new_local_user_can_login(api, settings, new_user):
    api.login(settings.username, settings.password, settings.totp_secret)
    created = api.create_local_user(new_user)
    assert created["username"] == new_user.username
    assert created["only_local_account"], "User was created, but not as a local account"

    api.logout()
    assert not api.is_logged_in(), "Session is still active after logout"

    api.login(new_user.username, new_user.password)
    assert api.get_current_user()["username"] == new_user.username
