# -*- coding: utf-8 -*-

from fastapi import status
from httpx import ReadTimeout, AsyncClient, Response, ConnectError, HTTPStatusError

from app.core.config import settings
from app.core.exception import WarningException, ErrorException
from app.domain.entities.search import EventListResponse
from app.domain.repositories.search import SearchRepo
from app.task.utils import parse_xml_events


class SearchProxyRepo(SearchRepo):
    async def search(
        self,
        starts_at: str,
        ends_at: str,
    ) -> EventListResponse:
        try:
            async with AsyncClient() as client:
                response: Response = await client.get(
                    url=settings.EXT_EVENTS_API,
                    timeout=settings.EXT_EVENTS_TIMEOUT,
                )

                response.raise_for_status()
                rows: list = parse_xml_events(
                    content=response.content,
                    starts_at=starts_at,
                    ends_at=ends_at,
                )

                # https://stackoverflow.com/questions/19110164/dumping-sqlalchemy-output-to-json
                return EventListResponse.parse_obj(
                    {
                        'data': {
                            'events': [row for row in rows]  # noqa
                        }
                    }
                )

        except HTTPStatusError:
            raise ErrorException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    'error': {
                        'code': status.HTTP_503_SERVICE_UNAVAILABLE,
                        'message': f'There was an error on external services: '
                                   f'external service error:{response.status_code}',
                    },
                    'data': None,
                }
            )

        except ReadTimeout:
            raise WarningException(
                status_code=status.HTTP_408_REQUEST_TIMEOUT,
                detail={
                    'error': {
                        'code': status.HTTP_408_REQUEST_TIMEOUT,
                        'message': f'There was an error on external services: '
                                   f'cannot reach service:{response.status_code}',
                    },
                    'data': None,
                }
            )
        except ConnectError:
            raise ErrorException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    'error': {
                        'code': status.HTTP_503_SERVICE_UNAVAILABLE,
                        'message': f'There was an error on external services: '
                                   f'cannot reach external service, unavailable',
                    },
                    'data': None,
                }
            )
