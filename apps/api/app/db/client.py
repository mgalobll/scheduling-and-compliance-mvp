from collections.abc import Iterator
from contextlib import contextmanager

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import get_settings

settings = get_settings()
pool = ConnectionPool(conninfo=settings.database_url, kwargs={"row_factory": dict_row}, open=False)


def open_pool() -> None:
    if pool.closed:
        pool.open()


def close_pool() -> None:
    if not pool.closed:
        pool.close()


@contextmanager
def get_cursor() -> Iterator:
    open_pool()
    with pool.connection() as connection:
        with connection.cursor() as cursor:
            yield cursor
        connection.commit()

