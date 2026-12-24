"""Idempotent schema migration script compatible with both PostgreSQL and SQLite."""
from sqlalchemy import inspect, text

from database import engine, init_db


def migrate():
    # Ensure base tables (users, wallet_scans) exist first.
    init_db()

    inspector = inspect(engine)
    existing_cols = {col["name"] for col in inspector.get_columns("wallet_scans")}

    columns_to_add = [
        ("user_id", "INTEGER REFERENCES users(id)"),
        ("active_time_span", "DOUBLE PRECISION NOT NULL DEFAULT 0.0" if engine.dialect.name == "postgresql" else "REAL NOT NULL DEFAULT 0.0"),
        ("large_transaction_ratio", "DOUBLE PRECISION NOT NULL DEFAULT 0.0" if engine.dialect.name == "postgresql" else "REAL NOT NULL DEFAULT 0.0"),
        ("incoming_outgoing_ratio", "DOUBLE PRECISION NOT NULL DEFAULT 0.0" if engine.dialect.name == "postgresql" else "REAL NOT NULL DEFAULT 0.0"),
        ("shap_data", "TEXT"),
        ("user_feedback", "INTEGER"),
    ]

    with engine.begin() as conn:
        for col_name, col_type in columns_to_add:
            if col_name in existing_cols:
                print(f"Column '{col_name}' already exists.")
                continue
            conn.execute(text(f"ALTER TABLE wallet_scans ADD COLUMN {col_name} {col_type};"))
            print(f"Added column '{col_name}'.")

    print(f"Migration complete on {engine.dialect.name}.")


if __name__ == "__main__":
    migrate()
