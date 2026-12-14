import logging

from playwright.sync_api import Page, expect

log = logging.getLogger(__name__)


class UserMenu:
    def __init__(self, page: Page):
        self.page = page
        self.button = page.get_by_role("banner").first.get_by_role("button").last
        self.sign_out = page.get_by_role("link", name="Sign Out")

    def expect_user(self, full_name: str) -> None:
        expect(self.button).to_have_accessible_name(full_name)

    def logout(self) -> None:
        log.info("Log out")
        self.button.click()
        self.sign_out.click()
