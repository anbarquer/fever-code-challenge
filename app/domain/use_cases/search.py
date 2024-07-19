# -*- coding: utf-8 -*-


from app.domain.entities.search import EventListResponse
from app.domain.repositories.search import SearchRepo


class SearchUseCase(object):
    repo: SearchRepo

    def __init__(
        self,
        repo: SearchRepo,
    ) -> None:
        self.repo = repo

    async def search(
        self,
        starts_at: str,
        ends_at: str,
    ) -> EventListResponse:
        return await self.repo.search(
            starts_at=starts_at,
            ends_at=ends_at,
        )
