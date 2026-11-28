from locust import LoadTestShape

from lib.stages import stage_for


class StepShape(LoadTestShape):
    """Add 40 users every 30 seconds"""

    stages = tuple(
        {"duration": 30 * step, "users": 40 * step, "spawn_rate": 40}
        for step in range(1, 8)
    )

    def tick(self):
        return stage_for(self.stages, self.get_run_time())
