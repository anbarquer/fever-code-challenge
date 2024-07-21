# -*- coding: utf-8 -*-

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.cors import CORSMiddleware

from app import openapi
from app.api import health
from app.api.v1.router import v1_router
from app.core.config import settings
from app.core.exception import http_unexpected_exception_handler, http_validation_error_handler

FastAPI.openapi = openapi

app = FastAPI(
    version='0.0.0',
    title=settings.PROJECT_NAME,
    openapi_url=f'{settings.OPENAPI_URL}',
    openapi_tags=[
        {
            'name': 'health',
            'description': 'Check if the service if up and running',
        },
        {
            'name': 'search',
            'description': 'List all the available events on a time range',
        },
    ]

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

# Use app.include_router(v1_router, prefix=settings.API_PREFIX) for prefix e.g: api/v1/...
app.include_router(v1_router)

app.add_exception_handler(StarletteHTTPException, http_unexpected_exception_handler)
app.add_exception_handler(RequestValidationError, http_validation_error_handler)

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=settings.API_PORT, reload=True)  # pragma: no cover
