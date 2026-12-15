"""HTTP app factory. Scientific contracts belong to the library."""

import os
from collections.abc import AsyncIterator, Callable
from contextlib import AsyncExitStack, asynccontextmanager
from typing import Annotated

from fastapi import Body, Depends, FastAPI, HTTPException, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.security import HTTPBearer
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from starlette.exceptions import HTTPException as HTTPError
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import __version__, catalog
from . import http_contracts as http
from .calculators.conversion import FACTORS
from .calculators.energy import activity_levels
from .calculators.optimization import SolverUnavailable
from .config import Settings
from .core import Contract, Data, DatasetUnavailable, dataset_info
from .lab_units import LABS
from .quantities import NUTRIENTS
from .references import CDC_NOTICE, SOURCES
from .registry import POPULATIONS, Method, dispatch
from .security import Gate, Limiter, Stats


class BatchItem(Contract):
    calculator: str
    inputs: Data


def invalid() -> JSONResponse:
    return JSONResponse({"error": {"code": "invalid_inputs"}}, 422)


def route_for(spec: Method) -> Callable[..., Data]:
    def run(inputs: Contract) -> Data:
        try:
            return spec.evaluate(inputs)
        except ValueError as exc:
            raise HTTPException(422, "invalid_inputs") from exc

    run.__annotations__["inputs"] = spec.request
    return run


def create_app(cfg: Settings | None = None) -> FastAPI:
    cfg = cfg or Settings()
    methods = catalog(include_specialist=cfg.specialist)
    stats = Stats()
    limiter = Limiter(cfg)
    remote = None
    if cfg.mcp:
        from .mcp import build_mcp

        remote = build_mcp(include_specialist=cfg.specialist).http_app(
            path="/",
            stateless_http=True,
            json_response=True,
            allowed_hosts=[s for h in cfg.hosts for s in (h, h + ":*")],
            allowed_origins=cfg.origins,
        )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        async with AsyncExitStack() as stack:
            if limiter.redis:
                stack.push_async_callback(limiter.redis.aclose)
                await limiter.redis.ping()
            if remote is not None:
                await stack.enter_async_context(remote.router.lifespan_context(remote))
            yield

    app = FastAPI(
        title="BioMathKit",
        version=__version__,
        lifespan=lifespan,
        responses=http.errors(400, 403, 429, 500, 503, 504),
        description="Published calculations for research and education. Check the method population and limitations before use. [Corresponding source](source).\n\n"
        + CDC_NOTICE,
        license_info={"name": "GNU Affero General Public License v3.0", "identifier": "AGPL-3.0-only"},
        swagger_ui_parameters={"persistAuthorization": False, "validatorUrl": None},
    )
    app.add_middleware(Gate, cfg=cfg, stats=stats, limiter=limiter)
    if cfg.origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=cfg.origins,
            allow_credentials=False,
            allow_methods=["GET", "POST", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type"],
            expose_headers=["Retry-After", "X-Request-ID"],
        )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=cfg.hosts, www_redirect=False)

    @app.exception_handler(SolverUnavailable)
    async def unavailable_solver(_: Request, exc: SolverUnavailable) -> JSONResponse:
        return JSONResponse({"error": {"code": "solver_unavailable"}}, 503)

    @app.exception_handler(DatasetUnavailable)
    async def unavailable(_: Request, exc: DatasetUnavailable) -> JSONResponse:
        return JSONResponse({"error": {"code": "dataset_unavailable"}}, 503)

    @app.exception_handler(RequestValidationError)
    async def validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        return invalid()

    @app.exception_handler(HTTPError)
    async def http_error(_: Request, exc: HTTPError) -> JSONResponse:
        return JSONResponse(
            {
                "error": {
                    "code": {422: "invalid_inputs", 404: "not_found", 405: "method_not_allowed"}.get(
                        exc.status_code, "request_failed"
                    )
                }
            },
            exc.status_code,
            headers=exc.headers,
        )

    @app.get(
        "/",
        response_model=http.Root,
        description="Discover the local documentation and corresponding source routes.",
    )
    def index() -> Data:
        return dict(name="BioMathKit", docs="docs", source="source")

    @app.get(
        "/health",
        response_model=http.Health,
        description="Check process liveness. This public probe does not test dependencies.",
    )
    def health() -> Data:
        return {"status": "alive"}

    @app.get(
        "/ready",
        response_model=http.Readiness,
        description="Check readiness, including Redis when configured. An unavailable dependency returns HTTP 503 with ready set to false.",
        responses={
            503: {
                "model": http.Readiness | http.ApiError,
                "description": "Dependency unavailable or request capacity exceeded.",
            }
        },
    )
    async def ready() -> Response:
        if limiter.redis:
            try:
                await limiter.redis.ping()
            except Exception:
                return JSONResponse({"ready": False}, 503)
        return JSONResponse({"ready": True})

    @app.get(
        "/version",
        response_model=http.Build,
        description="Read the running package, registry and source revision.",
    )
    def version() -> Data:
        return dict(
            version=__version__,
            revision=os.environ.get("BIOMATHKIT_REVISION", "development"),
            registry_version=__version__,
        )

    @app.get(
        "/source",
        response_model=http.Source,
        description="Find the AGPL source archive for this deployment.",
    )
    def source() -> Data:
        ref = os.getenv("BIOMATHKIT_REVISION", "development")
        revision = ref if ref != "development" else "refs/tags/v" + __version__
        return dict(
            license="AGPL-3.0-only",
            source=cfg.source_url or f"https://github.com/tar1na/biomathkit/archive/{revision}.tar.gz",
        )

    @app.get(
        "/v2/calculators",
        response_model=list[http.Record],
        description="List the enabled methods. Filters combine by intersection. Age ranges are discovery hints. Each request still checks its own population and input requirements.",
        responses=http.errors(422),
    )
    def catalogue(
        category: Annotated[str | None, Query(description="Exact category, for example growth.")] = None,
        population: Annotated[
            str | None, Query(description="Population name, for example adolescent or older_adult.")
        ] = None,
        age_years: Annotated[
            float | None, Query(description="Age in years, matched to the catalog age interval.")
        ] = None,
        reference: Annotated[
            str | None, Query(description="Exact source ID from /v2/references.")
        ] = None,
    ) -> list[Data]:
        return [
            s.info()
            for s in methods.values()
            if (not category or s.category == category)
            and s.supports(population)
            and (age_years is None or s.lower <= age_years < s.upper)
            and (not reference or reference in s.references)
        ]

    @app.get(
        "/v2/calculators/{calculator}",
        response_model=http.RecordDetail,
        description="Read one method and its complete request and response JSON Schemas.",
        responses=http.errors(404, 422),
    )
    def detail(
        calculator: Annotated[str, Path(description="Exact calculator ID from the catalog.")],
    ) -> Data:
        if calculator not in methods:
            raise HTTPException(404)
        s = methods[calculator]
        return dict(
            **s.info(), inputs=s.request.model_json_schema(), outputs=s.response.model_json_schema()
        )

    @app.get(
        "/v2/references",
        response_model=dict[str, str],
        description="Resolve scientific source IDs to URLs or bibliographic citations.",
    )
    def references() -> Data:
        return SOURCES

    @app.get(
        "/v2/datasets",
        response_model=dict[str, http.Dataset],
        description="List reference files with availability, SHA-256 checksums and source URLs.",
    )
    def datasets() -> Data:
        return dataset_info()

    app.add_api_route(
        "/v2/activity-levels",
        activity_levels,
        methods=["GET"],
        response_model=http.ActivityLevels,
        description="Read the distinct FAO and DRI physical activity bands and age boundaries.",
    )

    @app.get(
        "/v2/nutrients",
        description="Canonical nutrient identifiers and units for caller-supplied amounts.",
    )
    def nutrients() -> dict[str, str]:
        return NUTRIENTS

    @app.get(
        "/v2/populations",
        description="Population discovery ranges in years, inclusive start and exclusive end. Methods validate their exact boundaries.",
    )
    def populations() -> dict[str, tuple[float, float]]:
        return POPULATIONS

    @app.get(
        "/v2/units",
        response_model=http.Units,
        description="List common units and analyte-specific concentration factors. Use each method’s exact field names.",
    )
    def units() -> Data:
        return dict(
            mass=["kg", "g", "mg", "mcg"],
            length=["cm", "m"],
            age=["days", "months", "years"],
            energy=["kcal", "kJ", "MJ"],
            pressure=["mmHg"],
            interval=["ms"],
            mg_dl_to_mmol_l=FACTORS,
            laboratory=LABS,
        )

    # The gate enforces access before parsing the body. The dependency declares it in OpenAPI.
    auth = [
        Depends(
            HTTPBearer(
                auto_error=False,
                scheme_name="ClientKey",
                description="Bearer key for the shared calculation service.",
            )
        )
    ]
    operator = [
        Depends(
            HTTPBearer(
                auto_error=False,
                scheme_name="OperatorKey",
                description="Separate operator bearer key. Client keys do not authorize monitoring.",
            )
        )
    ]
    post_errors = http.errors(401, 413, 415, 422) if cfg.keys else http.errors(413, 415, 422)

    @app.get(
        "/metrics",
        dependencies=operator,
        response_class=Response,
        description="Read aggregate Prometheus metrics with an operator key. Disabled or unconfigured metrics return HTTP 404.",
        responses={
            **http.errors(401, 404),
            200: {
                "content": {"text/plain": {"schema": {"type": "string"}}},
                "description": "Prometheus exposition text.",
            },
        },
    )
    def metrics() -> Response:
        return Response(generate_latest(stats.registry), media_type=CONTENT_TYPE_LATEST)

    @app.post(
        "/v2/batch",
        dependencies=auth if cfg.keys else [],
        responses=post_errors,
        response_model=list[http.BatchSuccess | http.ApiError],
        response_model_exclude_unset=True,
        description="Send an ordered JSON array. Each entry consumes one calculation. Include at most one optimization. Invalid envelopes fail as a whole. A failed calculation inside a valid envelope returns an error in its original position.",
    )
    def batch(items: Annotated[list[BatchItem], Body(min_length=1, max_length=cfg.batch)]) -> list[Data]:
        if sum(item.calculator in {"diet-optimization", "meal-plan-optimization"} for item in items) > 1:
            raise HTTPException(422, "Only one optimization per batch")
        output: list[Data] = []
        for item in items:
            try:
                output.append(dispatch(methods, item.calculator, item.inputs))
            except SolverUnavailable:
                output.append({"error": {"code": "solver_unavailable"}})
            except DatasetUnavailable:
                output.append({"error": {"code": "dataset_unavailable"}})
            except ValueError:
                output.append(
                    {
                        "error": {
                            "code": "invalid_inputs"
                            if item.calculator in methods
                            else "unknown_calculator"
                        }
                    }
                )
        return output

    for spec in methods.values():
        app.add_api_route(
            f"/v2/calculate/{spec.slug}",
            route_for(spec),
            methods=["POST"],
            name=spec.slug,
            operation_id=spec.slug.replace("-", "_"),
            tags=[spec.category],
            response_model=spec.response,
            responses=post_errors,
            description=f"{spec.formula}\n\n{spec.limitation}\n\nReferences — "
            + ", ".join(spec.references),
            dependencies=auth if cfg.keys else [],
        )
    if remote is not None:
        app.mount("/mcp", remote)
    return app
