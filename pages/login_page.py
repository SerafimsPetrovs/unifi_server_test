import logging

from playwright.sync_api import Page, expect

from mfa import get_mfa_code

log = logging.getLogger(__name__)


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.get_by_label("Email or Username")
        self.password = page.get_by_label("Password")
        self.sign_in = page.get_by_role("button", name="Sign In")
        self.mfa_title = page.get_by_text("App Authentication")

    def open(self) -> None:
        self.page.goto("/login")

    def login(self, username: str, password: str) -> None:
        log.info("Log in as %s", username)
        self.username.fill(username)
        self.password.fill(password)
        self.sign_in.click()

    def enter_mfa_code(self, totp_secret: str) -> None:
        log.info("Enter MFA code")
        expect(self.mfa_title).to_be_visible()
        # 6 inputs, focus moves by itself
        self.page.get_by_role("textbox").first.click()
        self.page.keyboard.type(get_mfa_code(totp_secret), delay=50)
