import os
import subprocess
import sys
from urllib.parse import quote


def main() -> None:
    if "POSTGRES_HOST" in os.environ:
        user = quote(os.environ["POSTGRES_USER"], safe="")
        password = quote(os.environ["POSTGRES_PASSWORD"], safe="")
        database = quote(os.environ["POSTGRES_DB"], safe="")
        host = os.environ["POSTGRES_HOST"]
        os.environ["DATABASE_URL"] = f"postgresql+psycopg://{user}:{password}@{host}:5432/{database}"

    if subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"]).returncode:
        raise SystemExit("Database migration failed. Backend startup aborted.")
    os.execv(
        sys.executable,
        [sys.executable, "-m", "uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0"],
    )


if __name__ == "__main__":
    main()
