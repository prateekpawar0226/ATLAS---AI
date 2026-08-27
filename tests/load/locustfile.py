"""Locust Load Testing Definition for ATLAS.
Defines simulated user behaviors for high-concurrency API performance testing.
"""

from locust import HttpUser, task, between


class AtlasUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(3)
    def check_health(self):
        self.client.get("/health/live")

    @task(2)
    def check_readiness(self):
        self.client.get("/health/ready")

    @task(2)
    def get_readiness_scorecard(self):
        self.client.get("/api/v1/release/readiness")

    @task(1)
    def get_observability_summary(self):
        self.client.get("/api/v1/observability/summary")
