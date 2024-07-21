# -*- coding: utf-8 -*-

from fastapi import FastAPI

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
