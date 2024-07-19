# -*- coding: utf-8 -*-

import uvicorn
from app.api import health
from app.api.v1.router import v1_router
from app.core.config import settings
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.cors import CORSMiddleware

# Since we're already using our own error exceptions we're disabling the default 422 response from fastapi
# https://github.com/tiangolo/fastapi/discussions/6695
_openapi = FastAPI.openapi


def openapi(self: FastAPI):
    _openapi(self)

    for _, method_item in self.openapi_schema.get('paths').items():
        for _, param in method_item.items():
            responses = param.get('responses')
            # remove 422 response, also can remove other status code
            if '422' in responses:
                del responses['422']

    return self.openapi_schema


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


@app.exception_handler(StarletteHTTPException)
async def http_unexpected_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            'error': {
                'code': 'Generic error',
                'message': exc.detail,
            },
            'data': None,
        }
    )


@app.exception_handler(RequestValidationError)
async def http_validation_error_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            'error': {
                'code': 'The request was not correctly formed (missing required parameters, wrong types...)',
                'message': exc.errors(),
            },
            'data': None,
        }
    )


if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=settings.API_PORT, reload=True)  # pragma: no cover
