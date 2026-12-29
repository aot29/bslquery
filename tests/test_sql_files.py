"""Every @db_query method must have a matching, non-empty .sql file, and
every SQL constant must belong to a @db_query method.

@db_query sets __wrapped__ via functools.wraps, so decorated methods are
identifiable; the constant in bslquery.queries is the method name uppercased.
Methods are collected from BioSoundsLabDB, which inherits from
BioSoundsLabBase, so decorated methods defined in either class are found.
"""

import inspect

import bslquery.queries as queries
from bslquery.BioSoundsLabDB import BioSoundsLabDB


def _db_query_methods():
    return [
        name
        for name, member in inspect.getmembers(BioSoundsLabDB, predicate=inspect.isfunction)
        if hasattr(member, "__wrapped__")
    ]


def test_every_db_query_method_has_a_sql_constant():
    for name in _db_query_methods():
        sql = getattr(queries, name.upper(), None)
        assert sql is not None, f"bslquery.queries.{name.upper()} missing for {name}()"
        assert sql.strip(), f"queries/{name}.sql is empty"
        assert "%(" in sql or "%s" in sql or "SELECT" in sql.upper()


def _sql_constants():
    return {
        name
        for name, value in vars(queries).items()
        if name.isupper() and isinstance(value, str)
    }


def test_every_sql_constant_has_a_db_query_method():
    methods = {name.upper() for name in _db_query_methods()}
    for constant in _sql_constants():
        assert constant in methods, f"bslquery.queries.{constant} has no @db_query method"
