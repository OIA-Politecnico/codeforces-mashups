"""Shared helpers for fetching and caching Codeforces problem data."""

import csv
import json
import os
import re
import sys
from pathlib import Path

import requests

API_URL = "https://codeforces.com/api/problemset.problems"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / ".cache"
CACHE_FILE = CACHE_DIR / "cf_problems_cache.json"

# Matches URLs like:
#   /contest/{id}/problem/{index}
#   /problemset/problem/{id}/{index}
#   /gym/{id}/problem/{index}
URL_PATTERN = re.compile(
    r"codeforces\.com/(?:contest|gym|problemset/problem)/(\d+)(?:/problem)?/(\w+)"
)


def parse_url(url: str) -> tuple[int, str] | None:
    """Extract (contestId, index) from a Codeforces problem URL."""
    m = URL_PATTERN.search(url)
    if m:
        return int(m.group(1)), m.group(2)
    return None


def problem_url(problem: dict) -> str:
    """Build a canonical Codeforces URL for a problem dict."""
    return f"https://codeforces.com/problemset/problem/{problem['contestId']}/{problem['index']}"


def load_problems() -> list[dict]:
    """Return the full problem list, using a local cache or fetching from the API."""
    if os.path.isfile(CACHE_FILE):
        print("Using cached problem data.", file=sys.stderr)
        with open(CACHE_FILE, encoding="utf-8") as f:
            return json.load(f)

    print("Fetching problems from Codeforces API...", file=sys.stderr)
    resp = requests.get(API_URL, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") != "OK":
        raise RuntimeError(f"Codeforces API error: {data.get('comment', 'unknown')}")

    problems = data["result"]["problems"]
    CACHE_DIR.mkdir(exist_ok=True)
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(problems, f)

    return problems


CONTESTS_DIR = PROJECT_ROOT / "contests"
GYM_FILE = PROJECT_ROOT / "gym_problems.txt"


def load_used_problems() -> set[tuple[int, str]]:
    """Return the set of (contestId, index) keys already used in contest CSVs."""
    used: set[tuple[int, str]] = set()
    if not CONTESTS_DIR.is_dir():
        return used
    for csv_path in CONTESTS_DIR.glob("*.csv"):
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                parsed = parse_url(row.get("url", ""))
                if parsed:
                    used.add(parsed)
    return used


def load_gym_problems(used: set[tuple[int, str]] | None = None) -> list[str]:
    """Return gym URLs from gym_problems.txt, excluding already-used ones."""
    if not GYM_FILE.is_file():
        return []
    with open(GYM_FILE, encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]
    if used:
        urls = [u for u in urls if parse_url(u) not in used]
    return urls


def load_ratings() -> dict[tuple[int, str], int]:
    """Return a {(contestId, index): rating} mapping for all rated problems."""
    problems = load_problems()
    ratings: dict[tuple[int, str], int] = {}
    for p in problems:
        if "rating" in p:
            ratings[(p["contestId"], p["index"])] = p["rating"]
    return ratings
