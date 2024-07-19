# -*- coding: utf-8 -*-

from datetime import datetime
from io import BytesIO
from typing import Iterator

from fastapi import status
from httpx import Client, Response, HTTPStatusError, ReadTimeout, ConnectError
from lxml import etree

from app.core.config import settings
from app.core.exception import TaskErrorException, TaskWarningException


def retrieve_events_from_api(
) -> bytes:
    try:
        with Client() as client:
            response: Response = client.get(
                url=settings.EXT_EVENTS_API,
                timeout=settings.EXT_EVENTS_TIMEOUT,
            )

            response.raise_for_status()

            return response.content
    except HTTPStatusError:
        raise TaskErrorException(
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
        raise TaskWarningException(
            detail={
                'error': {
                    'code': status.HTTP_408_REQUEST_TIMEOUT,
                    'message': 'There was an error on external services: '
                               'cannot reach service: timeout',
                },
                'data': None,
            }
        )
    except ConnectError:
        raise TaskErrorException(
            detail={
                'error': {
                    'code': status.HTTP_503_SERVICE_UNAVAILABLE,
                    'message': 'There was an error on external services: '
                               'cannot reach service: unavailable',
                },
                'data': None,
            }
        )


def parse_xml_events(
    content: bytes,
) -> Iterator[dict]:
    """
        Parse XML file from endpoint using iterator to avoid memory consumption
    """

    for _, base_event in etree.iterparse(
        source=BytesIO(content),
        events=('end',),
        tag='base_event',
    ):
        if base_event.get('sell_mode').lower() == 'online':
            for event in base_event.findall('event'):
                event_start_dt: datetime = datetime.fromisoformat(
                    event.get('event_start_date').replace(
                        'Z',
                        '+00:00',
                    )
                )
                event_end_dt: datetime = datetime.fromisoformat(
                    event.get('event_end_date').replace(
                        'Z',
                        '+00:00',
                    )
                )

                for event_zone in base_event.findall('event'):
                    prices: list[float] = [
                        float(zone.get('price')) for zone in event_zone.findall('zone')
                    ]

                yield {
                    'event_id': base_event.get('base_event_id'),
                    'title': base_event.get('title'),
                    'min_price': min(prices) if prices else 0.0,
                    'max_price': max(prices) if prices else 0.0,
                    'start_date': event_start_dt.date().isoformat(),
                    'start_time': event_start_dt.time().isoformat(),
                    'end_date': event_end_dt.date().isoformat(),
                    'end_time': event_end_dt.time().isoformat(),
                }
