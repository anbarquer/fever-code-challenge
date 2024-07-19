# -*- coding: utf-8 -*-

from sqlalchemy import text

from app.core.config import settings
from app.domain.entities.search import EventListResponse
from app.domain.repositories.search import SearchRepo
from app.infra.database.sqlalchemy import async_db_session


class SearchDBRepo(SearchRepo):
    async def search(
        self,
        starts_at: str,
        ends_at: str,
    ) -> EventListResponse:
        async with async_db_session() as session:
            statement = text(
                text=settings.EVENTS_QUERY.format(
                    starts_at=starts_at,
                    ends_at=ends_at,
                ))
            result = await session.execute(
                statement=statement,
            )
            rows: list = result.fetchall()

        # https://stackoverflow.com/questions/19110164/dumping-sqlalchemy-output-to-json
        return EventListResponse.parse_obj(
            {
                'data': {
                    'events': [row._asdict() for row in rows]  # noqa
                }
            }
        )
