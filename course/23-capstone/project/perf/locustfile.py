"""Locust scenarios for the AI Support Platform. Requires `pip install locust` (not a project dependency)."""

import os
import random

from locust import HttpUser, between, task

QUESTIONS = [
    "How do I reset my password?",
    "What does error E-1042 mean?",
    "How long do refunds take?",
    "Where is my parcel?",
    "How much is the Pro plan?",
    "Do you sell gift vouchers?",
]


class Customer(HttpUser):
    wait_time = between(0.5, 2.0)

    def on_start(self) -> None:
        self.client.headers["Authorization"] = f"Bearer {os.environ.get('SP_TOKEN', '')}"

    @task(6)
    def ask(self) -> None:
        self.client.post("/ask", json={"question": random.choice(QUESTIONS)}, name="/ask")

    @task(2)
    def ask_stream(self) -> None:
        with self.client.post(
            "/ask/stream",
            json={"question": random.choice(QUESTIONS)},
            stream=True,
            catch_response=True,
            name="/ask/stream",
        ) as response:
            for _ in response.iter_lines():
                pass
            response.success()

    @task(1)
    def tickets(self) -> None:
        self.client.get("/tickets", name="/tickets")

    @task(1)
    def health(self) -> None:
        self.client.get("/healthz", name="/healthz")
