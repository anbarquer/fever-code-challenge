# -*- coding: utf-8 -*-

from abc import ABCMeta, abstractmethod
from typing import Any


class SearchRepo(metaclass=ABCMeta):

    @abstractmethod
    async def search(
        self,
        *args,
        **kwargs,
    ) -> Any:
        raise NotImplementedError
