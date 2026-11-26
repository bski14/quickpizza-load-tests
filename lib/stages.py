def stage_for(stages, run_time):
    """Return (users, spawn_rate) for this moment of the test, or None when it is over.

    `stages` is list of (end_time_seconds, users, spawn_rate), in time order
    """
    for stage in stages:
        if run_time < stage["duration"]:
            return stage["users"], stage["spawn_rate"]

    return None
