"""Composition root: build the container and the FastAPI app."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import FastAPI

from support_platform import __version__
from support_platform.api.agent import router as agent_router
from support_platform.api.qa import QAService
from support_platform.api.qa import router as qa_router
from support_platform.auth import MiniProvider, TokenVerifier
from support_platform.config import Settings
from support_platform.db import Repository, create_schema, make_engine
from support_platform.ingest import IngestionService
from support_platform.limits import SemanticCache, TokenBucket
from support_platform.limits import install as install_limits
from support_platform.llm import Budget, FakeLLM, LLMClient, LLMProvider
from support_platform.retrieval import Embedder, HashingEmbedder, HybridRetriever
from support_platform.sample_data import HELP_CENTRE
from support_platform.security import preprocess
from support_platform.telemetry import Telemetry, install
from support_platform.web.views import router as web_router


@dataclass
class Container:
    settings: Settings
    repo: Repository
    retriever: HybridRetriever
    ingestion: IngestionService
    llm: LLMClient
    qa: QAService
    provider: MiniProvider
    verifier: TokenVerifier


def build_container(
    settings: Settings | None = None,
    embedder: Embedder | None = None,
    providers: list[LLMProvider] | None = None,
    seed_sample_data: bool = True,
) -> Container:
    settings = settings or Settings()
    engine = make_engine(settings.database_url)
    create_schema(engine)
    repo = Repository(engine)
    retriever = HybridRetriever(embedder or HashingEmbedder())
    ingestion = IngestionService(repo, retriever)
    if seed_sample_data:
        ingestion.ingest_all(HELP_CENTRE)
    llm = LLMClient(providers or [FakeLLM()], budget=Budget(daily_usd=settings.daily_budget_usd))
    qa = QAService(
        retriever,
        llm,
        threshold=settings.refusal_threshold,
        cache=SemanticCache(retriever.embedder),
        preprocess=preprocess,
    )
    provider = MiniProvider(issuer=settings.oidc_issuer, audience=settings.oidc_audience)
    verifier = TokenVerifier(provider.jwks(), settings.oidc_issuer, settings.oidc_audience)
    return Container(settings, repo, retriever, ingestion, llm, qa, provider, verifier)


def create_app(
    container: Container | None = None,
    telemetry: Telemetry | None = None,
    limiter: TokenBucket | None = None,
) -> FastAPI:
    c = container or build_container()
    telemetry = telemetry or Telemetry()
    app = FastAPI(title="AI Support Platform", version=__version__)
    app.state.container, app.state.verifier, app.state.qa = c, c.verifier, c.qa
    app.include_router(qa_router)
    app.include_router(agent_router)
    app.include_router(web_router)
    install_limits(app, limiter or TokenBucket(rate_per_minute=c.settings.rate_limit_per_minute))
    install(app, telemetry)
    c.llm.on_usage = telemetry.record_llm

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    return app
