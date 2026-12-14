import pytest
from playwright.sync_api import Page, expect

from pages.admins_page import AdminsPage
from pages.login_page import LoginPage
from pages.user_menu import UserMenu


@pytest.mark.e2e
def test_new_local_user_can_login(page: Page, settings, new_user):
    login_page = LoginPage(page)
    admins_page = AdminsPage(page)
    user_menu = UserMenu(page)

    login_page.open()
    login_page.login(settings.username, settings.password)
    login_page.enter_mfa_code(settings.totp_secret)
    expect(user_menu.button).to_be_visible()

    admins_page.open()
    admins_page.create_local_user(new_user)
    admins_page.expect_user_in_list(new_user)

    user_menu.logout()
    expect(login_page.sign_in).to_be_visible()

    login_page.login(new_user.username, new_user.password)
    user_menu.expect_user(new_user.full_name)
