# -*- coding: utf-8 -*-

import gc
import os
from contextlib import asynccontextmanager, contextmanager

from app.core.config import settings
from app.core.exception import TaskErrorException, ErrorException
from fastapi import status
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import scoped_session, sessionmaker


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
    except Exception as exc:
        session.rollback()
        raise TaskErrorException(
            detail={
                'message': f'There was an error accessing the database: {str(exc)}'
            },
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
        future=True,  # Enable async functionality
        pool_size=1000,  # Set pool size to handle a large number of connections
        max_overflow=5000,  # Allow overflow connections beyond pool size
        pool_timeout=30,  # Timeout in seconds for getting a connection from the pool
        pool_recycle=3600  # Recycle connections after this many seconds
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
        raise ErrorException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                'message': f'There was an error accessing the database: {str(exc)}'
            },
        )

    finally:
        await async_session.close()
