"""Locust load test for the gateway. Run: locust -f locustfile.py --host http://localhost:8080"""

from locust import HttpUser, between, task

AUTH = {"Authorization": "Bearer load-test-token"}


class ChatUser(HttpUser):
    wait_time = between(1, 3)
    weight = 3

    @task(3)
    def triage_ticket(self) -> None:
        r = self.client.post(
            "/api/tickets",
            json={"customer": "acme", "subject": "Refund", "body": "charged twice"},
            headers=AUTH,
            name="POST /api/tickets",
        )
        if r.status_code == 201:
            self.client.post(
                f"/api/tickets/{r.json()['id']}/triage",
                headers=AUTH,
                name="POST /api/tickets/:id/triage",
            )

    @task(1)
    def health(self) -> None:
        self.client.get("/healthz", name="GET /healthz")


class AgentUser(HttpUser):
    wait_time = between(2, 5)
    weight = 1

    @task
    def list_open(self) -> None:
        self.client.get(
            "/api/tickets", params={"status": "open"}, headers=AUTH, name="GET /api/tickets"
        )
