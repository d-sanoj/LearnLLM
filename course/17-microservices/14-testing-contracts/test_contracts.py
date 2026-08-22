from pathlib import Path

import schemathesis
from hypothesis import HealthCheck, settings
from schemathesis.checks import not_a_server_error
from schemathesis.specs.openapi.checks import response_schema_conformance
from tickets.app import create_app
from tickets.repo import MemoryRepo, Ticket

from provider_check import (
    compare_openapi,
    load_contracts,
    type_mismatches,
    verify_consumer_contract,
)

CONSUMER, OPENAPI = load_contracts(Path(__file__).parent)


def test_consumer_contract_holds() -> None:
    assert verify_consumer_contract(lambda: create_app(MemoryRepo()), CONSUMER) == []


def test_provider_matches_lesson4_contract() -> None:
    assert compare_openapi(create_app(MemoryRepo()), OPENAPI) == []


def test_breaking_change_is_caught() -> None:
    class DropsSummary(MemoryRepo):
        def get(self, ticket_id: int) -> Ticket | None:
            t = super().get(ticket_id)
            return t

    def broken_app():  # type: ignore[no-untyped-def]
        app = create_app(DropsSummary())

        @app.middleware("http")
        async def strip(request, call_next):  # type: ignore[no-untyped-def]
            response = await call_next(request)
            if request.method == "PATCH":
                from fastapi.responses import JSONResponse

                return JSONResponse({"id": 1, "status": "triaged"}, status_code=200)
            return response

        return app

    errors = verify_consumer_contract(broken_app, CONSUMER)
    assert any("summary: missing" in e for e in errors)
    assert type_mismatches({"id": "integer"}, {"id": True}) == ["id: expected integer, got bool"]


schema = schemathesis.openapi.from_asgi("/openapi.json", create_app(MemoryRepo()))


@schema.parametrize()
@settings(max_examples=15, deadline=None, suppress_health_check=list(HealthCheck))
def test_schemathesis(case: schemathesis.Case) -> None:
    # No 5xx and every response matches its schema. The stricter default checks also flag
    # undocumented 400s for unparseable bodies and FastAPI's "null" query quirk: worth a read.
    case.call_and_validate(checks=[not_a_server_error, response_schema_conformance])  # type: ignore[list-item]
