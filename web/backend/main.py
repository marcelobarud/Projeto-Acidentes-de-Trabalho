"""API e build estático locais, servidos pela mesma origem no uso normal."""

import argparse
from contextlib import asynccontextmanager
from threading import Lock
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from .analytics import GROUPS, Analysis, Filters, Metadata, analyse, load_metadata
from .premium import PremiumAnalysis, PremiumFilters, analyse_premium, load_premium_metadata
from .snapshot import WEB, connect


@asynccontextmanager
async def lifespan(app: FastAPI):
    start = perf_counter()
    database = connect()
    try:
        app.state.database = database
        app.state.metadata = load_metadata(database)
        app.state.premium_metadata = load_premium_metadata(database, app.state.metadata)
        app.state.lock = Lock()
        print(f"Snapshot validado e catálogos carregados em {perf_counter() - start:.3f} s.", flush=True)
        yield
    finally:
        database.close()


app = FastAPI(title="CAT 2026 · API local", lifespan=lifespan, docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.get("/api/metadata", response_model=Metadata)
def metadata(request: Request) -> Metadata:
    return request.app.state.metadata


@app.get("/api/premium/metadata", response_model=Metadata)
def premium_metadata(request: Request) -> Metadata:
    return request.app.state.premium_metadata


def check_filters(filters: Filters, request: Request) -> None:
    catalogs = request.app.state.metadata
    for field in ("types", "cnae", "cbo", "ranking_cnae"):
        options = getattr(catalogs, "cnae" if field == "ranking_cnae" else field)
        if set(getattr(filters, field)) - {option.key for option in options}:
            raise HTTPException(status_code=422, detail="Uma seleção está fora do catálogo do snapshot.")
    if set(filters.anatomy) - GROUPS.keys():
        raise HTTPException(status_code=422, detail="Região anatômica desconhecida.")


@app.post("/api/analysis", response_model=Analysis)
def analysis(filters: Filters, request: Request) -> Analysis:
    check_filters(filters, request)
    with request.app.state.lock:
        return analyse(request.app.state.database, filters)


@app.post("/api/premium", response_model=PremiumAnalysis)
def premium(filters: PremiumFilters, request: Request) -> PremiumAnalysis:
    check_filters(filters, request)
    catalogs = request.app.state.metadata
    for selected, options in ((filters.ranking_cbo, catalogs.cbo), (filters.chart_types, catalogs.types)):
        if set(selected) - {option.key for option in options}:
            raise HTTPException(status_code=422, detail="Uma seleção está fora do catálogo do snapshot.")
    with request.app.state.lock:
        return analyse_premium(request.app.state.database, filters)


@app.get("/premium", include_in_schema=False)
@app.get("/premium/", include_in_schema=False)
def legacy_premium(request: Request) -> RedirectResponse:
    query = request.url.query
    return RedirectResponse(f"/?{query}" if query else "/")


if (WEB / "dist").is_dir():
    app.mount("/", StaticFiles(directory=WEB / "dist", html=True), name="dashboard")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inicie o dashboard CAT em 127.0.0.1.")
    parser.add_argument("--port", type=int, default=8766)
    uvicorn.run(app, host="127.0.0.1", port=parser.parse_args().port)
