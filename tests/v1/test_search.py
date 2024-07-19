# -*- coding: utf-8 -*-

from functools import partial
from unittest import mock

import pytest
from app.core.config import settings
from app.main import app
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_search_ok():
    with mock.patch('app.api.v1.endpoints.search.SearchDBRepo') as mock_search_repo:
        mock_search_repo.return_value.search = mock.AsyncMock()
        mock_search_repo.return_value.search.return_value = {
            'data': {
                'events': [
                    {
                        'id': 'f6d3c5c8-80ae-4a1e-9cb6-d2b7e6e450cd',
                        'event_id': 291,
                        'title': 'Camela en concierto',
                        'start_date': '2021-06-30',
                        'start_time': '21:00:00',
                        'end_date': '2021-06-30',
                        'end_time': '22:00:00',
                        'min_price': 20.00,
                        'max_price': 30.00
                    }
                ],
                'error': None,
            }
        }

        async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
            response = await test_client.get(
                url='/search/?',
                params={
                    'starts_at': '2021-02-10T00:00:00Z',
                    'ends_at': '2022-07-31T20:00:00Z',
                }
            )

    assert response.status_code == status.HTTP_200_OK
    assert mock_search_repo.call_count == 1
    assert mock_search_repo.return_value.search.await_count == 1
    assert response.json() == {
        'data': {
            'events': [
                {
                    'id': 'f6d3c5c8-80ae-4a1e-9cb6-d2b7e6e450cd',
                    'title': 'Camela en concierto',
                    'start_date': '2021-06-30',
                    'start_time': '21:00:00',
                    'end_date': '2021-06-30',
                    'end_time': '22:00:00',
                    'min_price': 20.0,
                    'max_price': 30.0
                }
            ]
        },
        'error': None
    }


@pytest.mark.asyncio
async def test_wrong_query_params_name_error():
    with mock.patch('app.api.v1.endpoints.search.SearchDBRepo') as mock_search_repo:
        mock_search_repo.return_value.search = mock.AsyncMock()
        mock_search_repo.return_value.search.return_value = {
            'data': {
                'events': [
                    {
                        'id': 'f6d3c5c8-80ae-4a1e-9cb6-d2b7e6e450cd',
                        'event_id': 291,
                        'title': 'Camela en concierto',
                        'start_date': '2021-06-30',
                        'start_time': '21:00:00',
                        'end_date': '2021-06-30',
                        'end_time': '22:00:00',
                        'min_price': 20.00,
                        'max_price': 30.00
                    }
                ],
                'error': None,
            }
        }

        async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
            response = await test_client.get(
                url='/search/?',
                params={
                    'starts': '2021-02-10T00:00:00Z',
                    'ends': '2022-07-31T20:00:00Z',
                }
            )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert mock_search_repo.call_count == 1
    assert mock_search_repo.return_value.search.await_count == 0
    assert response.json() == {
        'error': {
            'code': 'The request was not correctly formed (missing required parameters, wrong types...)',
            'message': [{'loc': ['query', 'starts_at'], 'msg': 'field required', 'type': 'value_error.missing'},
                        {'loc': ['query', 'ends_at'], 'msg': 'field required', 'type': 'value_error.missing'}]},
        'data': None
    }


@pytest.mark.asyncio
async def test_wrong_query_params_format_error():
    with mock.patch('app.api.v1.endpoints.search.SearchDBRepo') as mock_search_repo:
        mock_search_repo.return_value.search = mock.AsyncMock()
        mock_search_repo.return_value.search.return_value = {
            'data': {
                'events': [
                    {
                        'id': 'f6d3c5c8-80ae-4a1e-9cb6-d2b7e6e450cd',
                        'event_id': 291,
                        'title': 'Camela en concierto',
                        'start_date': '2021-06-30',
                        'start_time': '21:00:00',
                        'end_date': '2021-06-30',
                        'end_time': '22:00:00',
                        'min_price': 20.00,
                        'max_price': 30.00
                    }
                ],
                'error': None,
            }
        }

        async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
            response = await test_client.get(
                url='/search/?',
                params={
                    'starts_at': '2021-02-10',
                    'ends_at': '2022-07-31',
                }
            )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert mock_search_repo.call_count == 1
    assert mock_search_repo.return_value.search.await_count == 0
    assert response.json() == {
        'error': {
            'code': 'The request was not correctly formed (missing required parameters, wrong types...)',
            'message': [
                {'loc': ['query', 'starts_at'], 'msg': 'invalid datetime format', 'type': 'value_error.datetime'},
                {'loc': ['query', 'ends_at'], 'msg': 'invalid datetime format', 'type': 'value_error.datetime'}]},
        'data': None
    }


@pytest.mark.asyncio
async def test_method_not_allowed_error():
    async with AsyncClient(app=app, base_url=f'http://{settings.PROJECT_NAME}') as test_client:
        for req in (
            partial(test_client.put),
            partial(test_client.delete),
            partial(test_client.head),
            partial(test_client.options),
        ):
            response = await req(
                url='/search/',
                params={
                    'starts_at': '2021-02-10T00:00:00Z',
                    'ends_at': '2022-07-31T20:00:00Z',
                }
            )
            assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
