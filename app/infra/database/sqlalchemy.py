# -*- coding: utf-8 -*-

import gc
import os
from contextlib import asynccontextmanager, contextmanager

from fastapi import status
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import scoped_session, sessionmaker

from app.core.config import settings
from app.core.exception import TaskErrorException, WarningException


@contextmanager
def db_session():
    engine = create_engine(
        url=settings.DATABASE_URI.replace('+asyncpg', ''),
        echo=True if os.environ.get('LOG_LEVEL') in ('DEBUG', None) else False,
    )

    # https://stackoverflow.com/questions/17972020/how-to-execute-raw-sql-in-flask-sqlalchemy-app
    Session = scoped_session(sessionmaker(bind=engine))  # noqa
    session = Session()

    try:
        yield session
    except IntegrityError:
        pass
    except Exception as exc:
        session.rollback()
        raise TaskErrorException(
            detail={
                'error': {
                    'code': status.HTTP_503_SERVICE_UNAVAILABLE,
                    'message': f'There was an error accessing the database: {str(exc)}'
                },
                'data': None,
            }
        )

    finally:
        Session.remove()
        engine.dispose()
        gc.collect()  # Force db session instance delete


@asynccontextmanager
async def async_db_session():
    async_engine = create_async_engine(
        url=settings.DATABASE_URI,
        echo=True if os.environ.get('LOG_LEVEL') in ('DEBUG', None) else False,
    )

    # https://makimo.com/blog/connect-to-postgresql-with-sqlalchemy-and-asyncio/
    # https://docs.sqlalchemy.org/en/14/orm/extensions/asyncio.html
    async_session = async_sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
    )()

    try:
        yield async_session
    except Exception as exc:
        await async_session.rollback()
        raise WarningException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                'error': {
                    'code': status.HTTP_503_SERVICE_UNAVAILABLE,
                    'message': f'There was an error accessing the database: {str(exc)}'
                },
                'data': None,
            }
        )

    finally:
        await async_session.close()
