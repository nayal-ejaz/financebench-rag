from sqlalchemy import text

from finrag.db import get_engine


def main() -> None:
    """Print the PostgreSQL server version."""
    with get_engine().connect() as connection:
        print(connection.execute(text("SELECT version()")).scalar_one())


if __name__ == "__main__":
    main()
