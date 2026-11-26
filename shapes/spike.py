from locust import LoadTestShape

from lib.stages import stage_for


class SpikeShape(LoadTestShape):
    """Calm, a sudden 10x burst, then calm again"""

    stages = (
        {"duration": 30, "users": 10, "spawn_rate": 10},
        {"duration": 60, "users": 100, "spawn_rate": 100},
        {"duration": 90, "users": 10, "spawn_rate": 100},
    )

    def tick(self):
        return stage_for(self.stages, self.get_run_time())
