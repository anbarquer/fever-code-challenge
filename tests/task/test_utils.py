# -*- coding: utf-8 -*-

from unittest import mock

import pytest
from fastapi import status
from httpx import Response, HTTPStatusError, ReadTimeout, ConnectError

from app.core.exception import TaskErrorException, TaskWarningException
from app.task.utils import retrieve_events_from_api


def test_retrive_data_from_provider_utils_ok():
    with mock.patch('app.task.utils.Client') as mock_client_get:
        mock_client_get.return_value.get = mock.MagicMock()
        mock_client_get.return_value.get.return_value = Response(
            status_code=status.HTTP_200_OK,
        )
        retrieve_events_from_api()

    assert mock_client_get.call_count == 1


def test_retrieve_data_provider_network_error():
    mock_response = mock.Mock(spec=Response)
    mock_response.status_code = status.HTTP_403_FORBIDDEN
    mock_response.raise_for_status.side_effect = HTTPStatusError(
        message='Error',
        request=mock.Mock(),
        response=mock_response
    )

    with mock.patch('app.task.utils.Client') as mock_client:
        mock_client.return_value.__enter__.return_value.get.return_value = mock_response
        with pytest.raises(TaskErrorException) as exc_info:
            retrieve_events_from_api()

    err, *_ = exc_info.value.args
    assert mock_client.call_count == 1
    assert err == {
        'error': {
            'code': 503,
            'message': 'There was an error on external services: external service error:403'
        },
        'data': None
    }


def test_retrieve_data_provider_read_timeout_error():
    with mock.patch('app.task.utils.Client') as mock_client:
        mock_client.return_value.__enter__.return_value.get.side_effect = ReadTimeout(
            'Timeout waiting for external provider response'
        )
        with pytest.raises(TaskWarningException) as exc_info:
            retrieve_events_from_api()

    err, *_ = exc_info.value.args
    assert mock_client.call_count == 1
    assert err == {
        'error': {
            'code': 408,
            'message': 'There was an error on external services: cannot reach service: timeout'
        },
        'data': None
    }


def test_retrieve_data_provider_connect_error():
    with mock.patch('app.task.utils.Client') as mock_client:
        mock_client.return_value.__enter__.return_value.get.side_effect = ConnectError(
            'Cannot connect with external service'
        )
        with pytest.raises(TaskErrorException) as exc_info:
            retrieve_events_from_api()

    err, *_ = exc_info.value.args
    assert mock_client.call_count == 1
    assert err == {
        'error': {
            'code': 503,
            'message': 'There was an error on external services: cannot reach service: unavailable'
        },
        'data': None
    }
