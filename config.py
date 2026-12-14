import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    url: str
    username: str
    password: str = field(repr=False)
    totp_secret: str = field(repr=False)


def load_settings() -> Settings:
    load_dotenv()
    names = ["UOS_URL", "UOS_USERNAME", "UOS_PASSWORD", "UOS_TOTP_SECRET"]
    missing = [name for name in names if not os.getenv(name)]
    if missing:
        raise ValueError(f"Missing settings: {', '.join(missing)}. Check your .env file.")

    return Settings(
        url=os.environ["UOS_URL"].rstrip("/"),
        username=os.environ["UOS_USERNAME"],
        password=os.environ["UOS_PASSWORD"],
        totp_secret=os.environ["UOS_TOTP_SECRET"],
    )
