from pathlib import Path

from sqlalchemy import Engine, Inspector, Table, inspect

SQL_DIRECTORY = Path(__file__).resolve().parents[2] / "sql"


def run_sql_scripts(engine: Engine, *script_names: str) -> None:
    with engine.begin() as connection:
        for script_name in script_names:
            connection.exec_driver_sql((SQL_DIRECTORY / script_name).read_text())


def describe_schema(engine: Engine, tables: list[Table]) -> dict[str, dict[str, object]]:
    inspector = inspect(engine)
    return {table.name: _describe_table(inspector, table.name) for table in tables}


def _describe_table(inspector: Inspector, table_name: str) -> dict[str, object]:
    return {
        "columns": {
            (column["name"], str(column["type"]), column["nullable"]) for column in inspector.get_columns(table_name)
        },
        "primary_key": inspector.get_pk_constraint(table_name)["name"],
        "foreign_keys": {
            (key["name"], tuple(key["constrained_columns"]), key["referred_table"], key["options"].get("ondelete"))
            for key in inspector.get_foreign_keys(table_name)
        },
        "unique_constraints": {
            (constraint["name"], tuple(constraint["column_names"]))
            for constraint in inspector.get_unique_constraints(table_name)
        },
        "check_constraints": {constraint["name"] for constraint in inspector.get_check_constraints(table_name)},
        "indexes": {(index["name"], tuple(index["column_names"])) for index in inspector.get_indexes(table_name)},
    }
