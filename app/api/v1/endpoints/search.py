# -*- coding: utf-8 -*-

from fastapi import APIRouter, Depends

from app.domain.entities.search import EventListResponse, DatePeriod
from app.domain.use_cases.search import SearchUseCase
from app.infra.database.repositories.search import SearchDBRepo

router = APIRouter()


@router.get(
    path='/',
    response_model=EventListResponse,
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
