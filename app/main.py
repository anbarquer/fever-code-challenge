# -*- coding: utf-8 -*-

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.api import health
from app.api.v1.router import v1_router
from app.core.config import settings

app = FastAPI(
    version='0.0.0',
    title=settings.PROJECT_NAME,
    openapi_url=f'{settings.OPENAPI_URL}'
)

if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
    )

app.include_router(health.router, tags=['health'])
app.include_router(v1_router, prefix=settings.API_PREFIX)

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=settings.API_PORT, reload=True)  # pragma: no cover
