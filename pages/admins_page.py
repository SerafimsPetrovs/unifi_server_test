import logging

from playwright.sync_api import Page, expect

from models import LocalUser

log = logging.getLogger(__name__)


class AdminsPage:
    def __init__(self, page: Page):
        self.page = page
        self.add_person = page.get_by_role("button", name="Add New Person")
        self.account_type = page.get_by_role("radiogroup", name="Account Type")
        self.first_name = page.get_by_label("First Name")
        self.last_name = page.get_by_label("Last Name")
        self.role = page.get_by_role("listbox", name="Admin role")
        # checkbox has no label
        self.local_only = page.get_by_text("Local Account Only").locator(
            "xpath=following::input[@type='checkbox'][1]"
        )
        self.username = page.get_by_label("Username")
        self.password = page.get_by_label("Password")
        self.save = page.get_by_role("button", name="Save", exact=True)
        self.people = page.get_by_role("table", name="People")

    def open(self) -> None:
        with self._wait_for_org_data():
            self.page.goto("/admins")

    def create_local_user(self, user: LocalUser) -> None:
        log.info("Create local user %s", user.username)
        with self._wait_for_org_data():
            self.add_person.click()
        self.account_type.get_by_text("Admin", exact=True).click()
        self.local_only.check(force=True)
        self.first_name.fill(user.first_name)
        self.last_name.fill(user.last_name)
        self.username.fill(user.username)
        self.password.fill(user.password)
        self.role.click()
        self.page.get_by_role("option", name="View Only").click()
        expect(self.role).to_contain_text("View Only")
        self.save.click()
        expect(self.save).to_be_hidden()

    def expect_user_in_list(self, user: LocalUser) -> None:
        expect(self.people.get_by_role("row").filter(has_text=user.full_name)).to_be_visible()

    def _wait_for_org_data(self):
        # /org response clears the form, so wait for it
        # no organization = it fails twice
        failed = 0

        def is_last_response(response) -> bool:
            nonlocal failed
            if not response.url.split("?")[0].endswith("/api/v2/org"):
                return False
            if response.ok:
                return True
            failed += 1
            return failed == 2

        return self.page.expect_response(is_last_response)
