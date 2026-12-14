import logging
import time

import requests
import urllib3

from mfa import get_mfa_code
from models import LocalUser

# self-signed cert
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

log = logging.getLogger(__name__)

USERS_API = "/proxy/users/api/v2"


class ApiError(Exception):
    pass


class UosClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.verify = False

    def login(self, username: str, password: str, totp_secret: str | None = None) -> None:
        code = get_mfa_code(totp_secret) if totp_secret else ""
        response = self._request(
            "POST",
            "/api/auth/login",
            json={"username": username, "password": password, "token": code, "rememberMe": False},
        )
        # POST/PUT/DELETE need this
        self.session.headers["X-Csrf-Token"] = response.headers["X-Csrf-Token"]

    def logout(self) -> None:
        self._request("POST", "/api/auth/logout")
        self.session.headers.pop("X-Csrf-Token", None)

    def is_logged_in(self) -> bool:
        response = self.session.get(f"{self.base_url}/api/users/self", timeout=30)
        if response.status_code not in (200, 401):
            raise ApiError(f"Can't check the session, server returned {response.status_code}")
        return response.status_code == 200

    def get_current_user(self) -> dict:
        return self._request("GET", "/api/users/self").json()

    def create_local_user(self, user: LocalUser) -> dict:
        role_id = self._create_view_only_role()
        return self._users_request(
            "POST",
            "/user",
            json={
                "user_email": "",
                "first_name": user.first_name,
                "last_name": user.last_name,
                "username": user.username,
                "password": user.password,
                "only_local_account": True,
                "role_id": role_id,
            },
        )

    def find_user(self, username: str) -> dict | None:
        users = self._users_request("GET", "/users")
        return next((user for user in users if user["username"] == username), None)

    def delete_user(self, user_id: str) -> None:
        # can't delete active users
        self._users_request("PUT", f"/user/{user_id}/deactivate")
        self._users_request("DELETE", f"/user/{user_id}")

    def _create_view_only_role(self) -> str:
        # same as the web UI does
        role = self._users_request(
            "POST",
            "/custom_role",
            json={
                "name": f"role_private_{time.time_ns()}",
                "is_private": True,
                "permissions": [
                    {"manifest_unique_key": "network.management", "formulas": ["readonly"]},
                    {"manifest_unique_key": "system.management.user", "formulas": ["readonly"]},
                ],
                "permission_resources": [],
            },
        )
        return role["unique_id"]

    def _users_request(self, method: str, path: str, **kwargs):
        body = self._request(method, USERS_API + path, **kwargs).json()
        # 200 even on errors
        if body["codeS"] != "SUCCESS":
            raise ApiError(f"{method} {path} failed: {body['codeS']} - {body['msg']}")
        return body.get("data")

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        response = self.session.request(method, self.base_url + path, timeout=30, **kwargs)
        log.info("%s %s -> %s", method, path, response.status_code)
        if not response.ok:
            raise ApiError(f"{method} {path} returned {response.status_code}: {response.text[:300]}")
        return response
