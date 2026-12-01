"""Development slice baseline (before the seal): PG19 test books 0 and 1."""
from drive import run_books

DEV_BOOKS = [0, 1]

if __name__ == "__main__":
    run_books(DEV_BOOKS, "results/baseline")
