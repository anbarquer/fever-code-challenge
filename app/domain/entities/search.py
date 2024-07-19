# -*- coding: utf-8 -*-

from datetime import date, time, datetime
from uuid import UUID

from fastapi import status
from pydantic import BaseModel, validator

from app.core.config import settings
from app.core.exception import WarningException


class DatePeriod(BaseModel):
    starts_at: str
    ends_at: str

    @validator(
        'starts_at',
        'ends_at',
        pre=True,
    )
    def date_must_have_correct_format(
        cls,
        str_date,
    ) -> str:
        """
            Validate proper date format. If there is some kind of format error a ValueError exception will be raised
        """
        try:
            datetime.strptime(str_date, settings.FULL_DATE_FORMAT)

        except ValueError:
            raise WarningException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    'error': {
                        'code': status.HTTP_422_UNPROCESSABLE_ENTITY,
                        'message': f'Time data does not match the {settings.FULL_DATE_FORMAT} format'
                    },
                    'data': None,
                }
            )

        return str_date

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
