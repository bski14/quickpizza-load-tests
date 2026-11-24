def expect_status(resp, *allowed):
    """Fail a catch_response request unless its status is one of 'allowed'.

    Retuns True when the status is fine, so callers can stop checking early.
    """

    if resp.status_code in allowed:
        return True
    resp.failure(f"unexpected status {resp.status_code}")
    return False
