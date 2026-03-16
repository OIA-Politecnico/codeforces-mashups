import argparse
import csv
import random
import sys

from cf_api import CONTESTS_DIR, load_gym_problems, load_problems, load_used_problems, problem_url

SAMPLE_SIZE = 8
HARD_GAP = 300  # rating gap between the hardest "normal" problem and the final boss
MIN_RATING = 800


def pick_from_bucket(problems: list[dict], lo: int, hi: int) -> dict | None:
    """Pick a random problem with rating in [lo, hi]."""
    bucket = [p for p in problems if lo <= p.get("rating", -1) <= hi]
    return random.choice(bucket) if bucket else None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a contest with evenly-spaced difficulties and a hard final problem.",
    )
    parser.add_argument("hard_rating", type=int, help="Rating of the final (hardest) problem")
    parser.add_argument("-n", type=int, default=SAMPLE_SIZE, help=f"Total problems including the hard one (default {SAMPLE_SIZE})")
    parser.add_argument("-o", "--output", help="Output CSV file (default: auto-numbered in contests/)")
    args = parser.parse_args()

    # Auto-assign output path if not given: contests/contest{N}.csv
    if args.output is None:
        CONTESTS_DIR.mkdir(exist_ok=True)
        idx = 1
        while (CONTESTS_DIR / f"contest{idx}.csv").exists():
            idx += 1
        args.output = str(CONTESTS_DIR / f"contest{idx}.csv")

    normal_count = args.n - 1
    normal_max = args.hard_rating - HARD_GAP

    if normal_max < MIN_RATING:
        print(f"Error: hard_rating {args.hard_rating} is too low — normal range would be below {MIN_RATING}.", file=sys.stderr)
        sys.exit(1)

    problems = load_problems()
    used = load_used_problems()
    rated = [
        p for p in problems
        if "rating" in p
        and (p["contestId"], p["index"]) not in used
        and "*special" not in p.get("tags", [])
    ]
    gym_urls = load_gym_problems(used)
    if used:
        print(f"Excluding {len(used)} problems already used in past contests.", file=sys.stderr)

    # Build overlapping buckets for the normal problems.
    # Each bucket is 2*step wide, centred on an evenly-spaced point,
    # so every rating in the range is covered by two adjacent buckets.
    step = (normal_max - MIN_RATING) / normal_count
    # contest entries are (url, difficulty_str) tuples
    contest: list[tuple[str, str]] = []

    for i in range(normal_count):
        center = MIN_RATING + (i + 0.5) * step
        lo = max(MIN_RATING, round(center - step))
        hi = min(normal_max, round(center + step))

        pick = pick_from_bucket(rated, lo, hi)
        if pick is None:
            print(f"Warning: no problems in range [{lo}, {hi}], skipping bucket.", file=sys.stderr)
        else:
            contest.append((problem_url(pick), str(pick["rating"])))

    # Occasionally swap one normal slot for a gym problem
    if gym_urls and contest:
        gym_pick = random.choice(gym_urls)
        slot = random.randrange(len(contest))
        contest[slot] = (gym_pick, "")
        print(f"Inserted gym problem at slot {slot + 1}.", file=sys.stderr)

    # Final boss problem (exact rating)
    boss = pick_from_bucket(rated, args.hard_rating, args.hard_rating)
    if boss is None:
        print(f"Warning: no problems at rating {args.hard_rating}, trying ±100.", file=sys.stderr)
        boss = pick_from_bucket(rated, args.hard_rating - 100, args.hard_rating + 100)
    if boss:
        contest.append((problem_url(boss), str(boss["rating"])))
    else:
        print(f"Error: could not find a problem near rating {args.hard_rating}.", file=sys.stderr)

    # Output
    with open(args.output, "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["url", "difficulty"])
        for url, diff in contest:
            writer.writerow([url, diff])

    # Also print to stdout for visibility
    stdout_writer = csv.writer(sys.stdout)
    stdout_writer.writerow(["url", "difficulty"])
    for url, diff in contest:
        stdout_writer.writerow([url, diff])

    print(f"Wrote {len(contest)} problems to {args.output}.", file=sys.stderr)


if __name__ == "__main__":
    main()
