import logging
import time
from pathlib import Path

import pyotp

log = logging.getLogger(__name__)

# in a file so the next run sees it too
LAST_USED = Path(__file__).parent / ".last_mfa_period"


def get_mfa_code(secret: str) -> str:
    # each code works only once
    totp = pyotp.TOTP(secret)
    last_period = int(LAST_USED.read_text()) if LAST_USED.exists() else 0

    if _current_period(totp) <= last_period:
        log.info("MFA code was already used, waiting for the next one")
        while _current_period(totp) <= last_period:
            time.sleep(0.5)

    period = _current_period(totp)
    LAST_USED.write_text(str(period))
    return totp.at(period * totp.interval)


def _current_period(totp: pyotp.TOTP) -> int:
    return int(time.time()) // totp.interval
