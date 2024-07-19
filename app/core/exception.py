# -*- coding: utf-8 -*-

import sys
from typing import Any, Optional

from fastapi import HTTPException

from app.core.extension import logger


class WarningException(HTTPException):
    def __init__(
        self,
        status_code: int,
        detail: Any = None,
        headers: Optional[dict[str, Any]] = None,
    ) -> None:
        logger.warning('status_code: %s:detail: %s:headers: %s' % (status_code, detail, headers))
        super().__init__(status_code=status_code, detail=detail, headers=headers)


class ErrorException(HTTPException):
    def __init__(
        self,
        status_code: int,
        detail: Any = None,
        headers: Optional[dict[str, Any]] = None,
    ) -> None:
        logger.error('status_code: %s:detail: %s:headers: %s' % (status_code, detail, headers))
        super().__init__(status_code=status_code, detail=detail, headers=headers)


class CriticalException(HTTPException):
    def __init__(
        self,
        status_code: int,
        detail: Any = None,
        headers: Optional[dict[str, Any]] = None,
    ) -> None:
        logger.critical('status_code: %s:detail: %s:headers: %s' % (status_code, detail, headers))
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        sys.exit(detail)


class TaskWarningException(Exception):
    def __init__(
        self,
        detail: Any = None,
    ) -> None:
        logger.warning('detail: %s' % detail)
        super().__init__(detail)


class TaskErrorException(Exception):
    def __init__(
        self,
        detail: Any = None,
    ) -> None:
        logger.error('detail: %s' % detail)
        super().__init__(detail)
