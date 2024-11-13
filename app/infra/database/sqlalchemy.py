# -*- coding: utf-8 -*-

import gc
from contextlib import asynccontextmanager, contextmanager
from asyncio import current_task

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker, async_scoped_session
from sqlalchemy.orm import scoped_session, sessionmaker

from app.core.exception import TaskErrorException, ErrorException
from app.core.extension import async_engine, engine


@contextmanager
def db_session():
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
    # https://makimo.com/blog/connect-to-postgresql-with-sqlalchemy-and-asyncio/
    # https://docs.sqlalchemy.org/en/14/orm/extensions/asyncio.html
    Session = async_scoped_session(  # noqa
        async_sessionmaker(
            bind=async_engine,
            class_=AsyncSession,
        ),
        scopefunc=current_task,
    )

    async_session: Session = Session()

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
