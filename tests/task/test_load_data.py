# -*- coding: utf-8 -*-

from unittest import mock

from lxml.etree import XMLSyntaxError

from app.task.search import task_load_external_data

sample_xml = """
    <eventList>
       <output>
          <base_event base_event_id="1" sell_mode="online" title="Sample Event 1">
             <event event_start_date="2021-06-30T21:00:00" event_end_date="2021-06-30T22:00:00" event_id="1"
             sell_from="2020-07-01T00:00:00" sell_to="2021-06-30T20:00:00" sold_out="false">
                <zone zone_id="1" capacity="100" price="10.00" name="Zone 1" numbered="true" />
                <zone zone_id="2" capacity="50" price="20.00" name="Zone 2" numbered="true" />
             </event>
          </base_event>
          <base_event base_event_id="2" sell_mode="online" title="Sample Event 2">
             <event event_start_date="2021-07-01T20:00:00" event_end_date="2021-07-01T21:00:00" event_id="2"
              sell_from="2021-01-01T00:00:00" sell_to="2021-07-01T19:50:00" sold_out="false">
                <zone zone_id="3" capacity="200" price="15.00" name="Zone 3" numbered="true" />
                <zone zone_id="4" capacity="150" price="25.00" name="Zone 4" numbered="true" />
             </event>
          </base_event>
       </output>
    </eventList>
"""

sample_events = [
    {
        'event_id': '1',
        'title': 'Sample Event 1',
        'min_price': 10.0,
        'max_price': 20.0,
        'start_date': '2021-06-30',
        'start_time': '21:00:00',
        'end_date': '2021-06-30',
        'end_time': '22:00:00',
    },
    {
        'event_id': '2',
        'title': 'Sample Event 2',
        'min_price': 15.0,
        'max_price': 25.0,
        'start_date': '2021-07-01',
        'start_time': '20:00:00',
        'end_date': '2021-07-01',
        'end_time': '21:00:00',
    },
]


def test_load_external_data_ok():
    with mock.patch('app.task.search.retrieve_events_from_api', return_value=sample_xml):
        with mock.patch('app.task.search.parse_xml_events', return_value=sample_events):
            with mock.patch('app.task.search.db_session') as mock_db_session:
                mock_session = mock.MagicMock()
                mock_db_session.return_value.__enter__.return_value = mock_session

                task_load_external_data()

    assert mock_session.commit.call_count == 1
    assert mock_session.execute.call_count == 1


def test_load_external_data_empty():
    with mock.patch('app.task.search.retrieve_events_from_api', return_value=sample_xml):
        with mock.patch('app.task.search.parse_xml_events', return_value=[]):
            with mock.patch('app.task.search.db_session') as mock_db_session:
                mock_session = mock.MagicMock()
                mock_db_session.return_value.__enter__.return_value = mock_session

                task_load_external_data()

    assert mock_session.commit.call_count == 0
    assert mock_session.execute.call_count == 0


def test_task_load_external_data_xml_syntax_error():
    with mock.patch('app.task.search.retrieve_events_from_api', return_value=''):
        with mock.patch('app.task.search.parse_xml_events',
                        side_effect=XMLSyntaxError('Wrong XML format', None, None, 1, 1)):
            with mock.patch('app.task.search.db_session') as mock_db_session:
                task_load_external_data()

    assert mock_db_session.commit.call_count == 0
    assert mock_db_session.execute.call_count == 0


def test_task_load_external_data_unexpected_error():
    with mock.patch('app.task.search.retrieve_events_from_api', return_value=sample_xml):
        with mock.patch('app.task.search.parse_xml_events', side_effect=Exception('Unexpected error')):
            with mock.patch('app.task.search.db_session') as mock_db_session:
                task_load_external_data()

    assert mock_db_session.commit.call_count == 0
    assert mock_db_session.execute.call_count == 0
