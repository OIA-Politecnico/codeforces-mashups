# Contest Helper

Tools for building practice contests from Codeforces problems.

## Project layout

```
├── src/                  # Scripts and shared module
│   ├── cf_api.py         # Shared: Codeforces API access, caching, URL helpers
│   ├── random_contest.py # Generate a contest with balanced difficulty
│   ├── get_difficulty.py # Look up ratings for a list of problem URLs
│   ├── get_urls.py       # Extract URLs from an arbitrary text file
│   └── rating_curves.py  # Visualise rating distributions across CF contests
├── contests/             # Generated/hand-made contest CSVs
├── gym_problems.txt      # Hand-curated gym problem URLs (one per line)
├── problems.txt          # Input problem URL list for get_difficulty.py
└── .cache/               # Auto-generated API cache (gitignored)
```

## Requirements

- Python 3.10+
- `requests`, `beautifulsoup4` (for API/scraping)
- `matplotlib`, `numpy` (only for `rating_curves.py`)

## Scripts

### `random_contest.py` — Generate a contest

Picks random Codeforces problems with linearly increasing difficulty, plus a
harder "final boss" problem.

```bash
# 7 problems from 800–1500 + one at 1800, saved to contests/contest{N}.csv
python3 src/random_contest.py 1800

# Customize problem count
python3 src/random_contest.py 1800 -n 6

# Write to a specific file instead of auto-numbering
python3 src/random_contest.py 1800 -o contests/mycontest.csv
```

**How it works:**

- The single argument is the "final boss" rating. The remaining N−1 problems
  are spread evenly from 800 up to `hard_rating − 300`.
- Rating buckets overlap so adjacent slots can produce varied ratings.
- Problems already used in any CSV under `contests/` are excluded.
- Problems tagged `*special` are excluded.
- If `gym_problems.txt` has available entries, one gym problem is randomly
  swapped into a normal slot (gym problems have no rating).
- Output is auto-saved to `contests/contest{N}.csv` (lowest unused number)
  and also printed to stdout.

### `get_difficulty.py` — Look up problem ratings

Takes a file of Codeforces URLs (one per line) and prints a CSV with their
difficulty ratings.

```bash
# Uses problems.txt by default
python3 src/get_difficulty.py

# Or specify a different file
python3 src/get_difficulty.py mylist.txt

# Save to a file
python3 src/get_difficulty.py > rated.csv
```

### `get_urls.py` — Extract URLs from text

Pulls all URLs out of any text file (notes, chat logs, etc.).

```bash
python3 src/get_urls.py input.txt
```

### `rating_curves.py` — Visualise CF rating curves

Generates a 4-panel plot showing how ratings are distributed across problem
positions in real Codeforces contests. Saves `rating_curves.png`.

```bash
python3 src/rating_curves.py
```

## Data files

| File | Purpose |
|---|---|
| `gym_problems.txt` | Add gym problem URLs here (one per line) for inclusion in generated contests. |
| `problems.txt` | Input URL list for `get_difficulty.py`. |
| `contests/*.csv` | Contest files (CSV with `url` and `difficulty` columns). Used by the generator to avoid repeating problems. |

## Caching

The first run of any script that needs problem data fetches the full problem
set from the Codeforces API and caches it in `.cache/cf_problems_cache.json`.
Subsequent runs use the cache. Delete the file to force a refresh:

```bash
rm .cache/cf_problems_cache.json
```
