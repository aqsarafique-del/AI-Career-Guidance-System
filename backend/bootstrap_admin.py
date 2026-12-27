import sys

from backend.admin import create_admin_from_env
from backend.database import SessionLocal


def main() -> int:
    with SessionLocal() as db:
        if create_admin_from_env(db):
            print("Admin created.")
        else:
            print("No ADMIN_EMAIL/ADMIN_PASSWORD set, or admin already exists. No changes made.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
