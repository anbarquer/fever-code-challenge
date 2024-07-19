# -*- coding: utf-8 -*-

from datetime import datetime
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
                    'message': f'There was an error on external services: '
                               f'cannot reach service:{response.status_code}',
                },
                'data': None,
            }
        )
    except ConnectError:
        raise TaskErrorException(
            detail={
                'error': {
                    'code': status.HTTP_503_SERVICE_UNAVAILABLE,
                    'message': f'There was an error on external services: '
                               f'cannot reach external service, unavailable',
                },
                'data': None,
            }
        )


def parse_xml_events(
    content: bytes,
    starts_at: str | None = None,
    ends_at: str | None = None,
    bulk_load: bool = False,
) -> Iterator[dict]:
    root = etree.fromstring(content)

    if starts_at is not None and ends_at is not None:
        starts_at_dt: datetime = datetime.strptime(starts_at, settings.FULL_DATE_FORMAT)
        ends_at_dt: datetime = datetime.strptime(ends_at, settings.FULL_DATE_FORMAT)

    for base_event in root.xpath('.//base_event[@sell_mode="online"]'):
        for event in base_event.xpath('event'):
            prices = [
                float(zone.get('price')) for zone in event.xpath('zone')
            ]
            min_price: float = min(prices) if prices else 0.0
            max_price: float = max(prices) if prices else 0.0

            event_start_dt: datetime = datetime.fromisoformat(
                event.get('event_start_date').replace('Z', '+00:00')
            )
            event_end_dt: datetime = datetime.fromisoformat(
                event.get('event_end_date').replace('Z', '+00:00')
            )

            # Check dates before yielding new events. if we're loading from a task we return every event in the
            # external provider
            condition: bool = starts_at_dt <= event_start_dt and event_end_dt <= ends_at_dt \
                if bulk_load is False else bulk_load

            if condition:
                yield {
                    'title': base_event.get('title'),
                    'start_date': event_start_dt.date().isoformat(),
                    'start_time': event_start_dt.time().isoformat(),
                    'end_date': event_end_dt.date().isoformat(),
                    'end_time': event_end_dt.time().isoformat(),
                    'min_price': min_price,
                    'max_price': max_price
                }
