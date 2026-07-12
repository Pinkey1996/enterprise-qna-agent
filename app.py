"""Main FastAPI application entrypoint for the Enterprise QnA Agent.

This module creates the FastAPI `app`, registers middleware for optional
API-key protection, and includes the API router.
"""

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from api.routes import router

app = FastAPI(
    title="Enterprise FMCG QnA Agent",
    version="1.0.0",
    description="Multi-agent prototype for structured data, documents, web context, and code requests.",
)


@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    if request.url.path in {"/health", "/docs", "/openapi.json"}:
        return await call_next(request)

    api_key = os.getenv("API_KEY")
    if not api_key:
        return await call_next(request)

    provided_key = request.headers.get("x-api-key")
    if provided_key != api_key:
        return JSONResponse(status_code=401, content={"detail": "Invalid or missing API key"})
    return await call_next(request)


app.include_router(router)
