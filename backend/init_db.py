"""Command-line entry point for initializing the SQLite database."""

try:
    # Allows: python -m backend.init_db
    from .database import initialize_database
except ImportError:
    # Allows: python backend/init_db.py
    from database import initialize_database


def main() -> None:
    """Initialize the database and print a beginner-friendly result."""

    try:
        initialize_database()
        print("Database initialized successfully.")
    except RuntimeError as error:
        print(error)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
