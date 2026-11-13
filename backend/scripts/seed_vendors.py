"""Seed the approved vendor list. Run with: uv run python -m scripts.seed_vendors"""

from app.database.repositories.vendors import VendorRepository
from app.database.session import SessionLocal

VENDORS = [
    "Acme Corp",
    "Globex Corporation",
    "Initech LLC",
    "Umbrella Ltd",
    "Stark Industries",
]


def main() -> None:
    with SessionLocal() as session:
        vendors = VendorRepository(session)
        for name in VENDORS:
            if vendors.exists(name):
                print(f"skip  {name}")
                continue
            vendors.add(name)
            print(f"added {name}")


if __name__ == "__main__":
    main()
