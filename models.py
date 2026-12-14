import secrets
from dataclasses import dataclass, field


@dataclass(frozen=True)
class LocalUser:
    username: str
    first_name: str
    last_name: str
    password: str = field(repr=False)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


def random_user() -> LocalUser:
    suffix = secrets.token_hex(4)
    return LocalUser(
        username=f"qa-{suffix}",
        first_name="Test",
        last_name=suffix,
        password=f"Qa1!{secrets.token_hex(8)}",
    )
