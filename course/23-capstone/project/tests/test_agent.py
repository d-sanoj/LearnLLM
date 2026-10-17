import pytest
from fastapi.testclient import TestClient

from support_platform.agent import Agent, RuleBasedPlanner, approval_id
from support_platform.app import Container, build_container, create_app
from support_platform.auth import ROLE_SCOPES, Principal
from support_platform.tools import TOOLS, ToolContext, validate_args


@pytest.fixture
def container() -> Container:
    return build_container()


def ctx_for(c: Container, role: str = "customer", email: str = "ana@example.com") -> ToolContext:
    user = c.repo.get_user("acme", email) or c.repo.add_user("acme", email, role)
    return ToolContext(
        Principal("u1", "acme", role, frozenset(ROLE_SCOPES[role]), email),
        c.repo,
        c.retriever,
        user.id,
    )


def test_search_answer_with_citation(container: Container) -> None:
    result = Agent(RuleBasedPlanner()).run(ctx_for(container), "How do I reset my password?")
    assert "Forgot password" in result.answer and "[1: Account > Password reset]" in result.answer
    assert [s["tool"] for s in result.steps] == ["search_knowledge"]


def test_ticket_creation_needs_matching_approval(container: Container) -> None:
    agent, ctx = Agent(RuleBasedPlanner()), ctx_for(container)
    message = "Please open a ticket about my card being charged twice"
    pending = agent.run(ctx, message)
    assert pending.pending_approval and container.repo.list_tickets("acme") == []
    assert agent.run(ctx, message, approve="0" * 16).pending_approval  # wrong id: still pending
    done = agent.run(ctx, message, approve=pending.pending_approval["approval_id"])
    tickets = container.repo.list_tickets("acme")
    assert "opened ticket" in done.answer and len(tickets) == 1 and tickets[0].category == "billing"
    status = agent.run(ctx, f"What is the status of ticket #{tickets[0].id}?")
    assert "is open" in status.answer
    other = ctx_for(container, email="bob@example.com")
    assert (
        "not found" in agent.run(other, f"status of ticket {tickets[0].id}").answer
    )  # not bob's ticket
    assert agent.audit[-1]["ok"] is False
