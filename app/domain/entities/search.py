# -*- coding: utf-8 -*-

from datetime import date, time, datetime
from uuid import UUID

from pydantic import BaseModel


class DatePeriod(BaseModel):
    starts_at: datetime
    ends_at: datetime

    class Config:
        schema_extra: dict = {
            'examples': [
                {
                    'starts_at': '2017-07-21T17:32:28Z',
                    'ends_at': '2021-07-21T17:32:28Z',
                }
            ]
        }


class EventSummary(BaseModel):
    id: UUID
    title: str
    start_date: date
    start_time: time
    end_date: date
    end_time: time
    min_price: float
    max_price: float

    class Config:
        schema_extra: dict = {
            'examples': [
                {
                    'id': '8ecb58c4-21d1-4acb-a0b3-e58af5635da9',
                    'title': 'Concert A',
                    'start_date': '2024-07-18',
                    'start_time': '20:00:00',
                    'end_date': '2024-07-18',
                    'end_time': '22:00:00',
                    'min_price': 30,
                    'max_price': 50
                }
            ]
        }


class EventList(BaseModel):
    events: list[EventSummary]

    class Config:
        schema_extra: dict = {
            'examples': [
                {
                    'events': [
                        {
                            'id': '8ecb58c4-21d1-4acb-a0b3-e58af5635da9',
                            'title': 'Concert A',
                            'start_date': '2024-07-18',
                            'start_time': '20:00:00',
                            'end_date': '2024-07-18',
                            'end_time': '22:00:00',
                            'min_price': 30,
                            'max_price': 50,
                        },
                    ]
                }
            ]
        }


class EventListResponse(BaseModel):
    data: EventList
    error: dict | None = None

    class Config:
        schema_extra: dict = {
            'examples': [
                {
                    'data': {
                        'events': [
                            {
                                'id': '8ecb58c4-21d1-4acb-a0b3-e58af5635da9',
                                'title': 'Concert A',
                                'start_date': '2024-07-18',
                                'start_time': '20:00:00',
                                'end_date': '2024-07-18',
                                'end_time': '22:00:00',
                                'min_price': 30,
                                'max_price': 50,
                            },
                        ]
                    },
                    'error': None,
                }
            ]
        }
