# -*- coding: utf-8 -*-

from app.domain.entities.search import EventListResponse, DatePeriod
from app.domain.use_cases.search import SearchUseCase
from app.infra.database.repositories.search import SearchDBRepo
from fastapi import APIRouter, Depends

router = APIRouter()


@router.get(
    path='/',
    response_model=EventListResponse,
    responses={
        200: {
            'description': 'List of plans'
        },
        400: {
            'description': 'The request was not correctly formed (missing required parameters, wrong types...)',
            'content': {
                'application/json': {
                    'example': {
                        'error': {
                            'code': 'The request was not correctly formed',
                            'message': '[{"loc":["query","ends_at"],"msg":'
                                       '"invalid datetime format","type":"value_error.datetime"}]}',
                        },
                        'data': None
                    }
                },
            },
        },
        500: {
            'description': 'Generic error',
            'content': {
                'application/json': {
                    'example': {
                        'error': {
                            'code': 'Generic error',
                            'message': 'There was an error accessing the database: database \"db\" does not exist',
                        },
                        'data': None,
                    }
                },
            },
        }
    }
)
async def search(
    dates: DatePeriod = Depends(),
    use_case=Depends(
        lambda: SearchUseCase(
            repo=SearchDBRepo(),
        )
    )
) -> EventListResponse:
    return await use_case.search(
        starts_at=dates.starts_at,
        ends_at=dates.ends_at,
    )
