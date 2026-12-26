"""SQLite database connection and initialization helpers."""

import sqlite3
from pathlib import Path


# Resolve the project and database locations from this file, not the terminal
# working directory.
PROJECT_DIRECTORY = Path(__file__).resolve().parent.parent
DATABASE_DIRECTORY = PROJECT_DIRECTORY / "database"
DATABASE_PATH = DATABASE_DIRECTORY / "placement.db"


def get_database_connection() -> sqlite3.Connection:
    """Return an open SQLite connection with foreign-key checks enabled.

    The caller is responsible for closing the connection. The caller should
    also commit or roll back changes when modifying the database.
    """

    DATABASE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create the tables and apply safe, repeatable schema updates.

    Existing registrations are preserved when the student_name column is
    added. No sample records are inserted.
    """

    connection = None

    try:
        connection = get_database_connection()

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS companies (
                company_id INTEGER PRIMARY KEY,
                company_name TEXT NOT NULL UNIQUE,
                min_cgpa REAL NOT NULL
                    CHECK (min_cgpa >= 0 AND min_cgpa <= 10)
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS registrations (
                registration_id INTEGER PRIMARY KEY,
                student_usn TEXT NOT NULL,
                student_name TEXT NOT NULL,
                company_id INTEGER NOT NULL,
                cgpa REAL NOT NULL
                    CHECK (cgpa >= 0 AND cgpa <= 10),
                branch TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK (status IN ('Registered', 'Eligible', 'Not Eligible')),
                UNIQUE (student_usn, company_id),
                FOREIGN KEY (company_id)
                    REFERENCES companies(company_id)
            )
            """
        )

        # Older databases may already have registrations without student_name.
        # SQLite needs a default when adding a NOT NULL column to a populated
        # table; legacy rows receive an empty value until their names are set.
        registration_columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(registrations)")
        }
        if "student_name" not in registration_columns:
            connection.execute(
                """
                ALTER TABLE registrations
                ADD COLUMN student_name TEXT NOT NULL DEFAULT ''
                """
            )

        connection.commit()

    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise RuntimeError(f"Database initialization failed: {error}") from error

    finally:
        if connection is not None:
            connection.close()
