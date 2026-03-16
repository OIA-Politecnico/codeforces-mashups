import csv
import sys

from cf_api import PROJECT_ROOT, load_ratings, parse_url

PROBLEMS_FILE = PROJECT_ROOT / "problems.txt"


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else PROBLEMS_FILE

    with open(path, encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    ratings = load_ratings()
    print(f"Loaded ratings for {len(ratings)} problems.", file=sys.stderr)

    writer = csv.writer(sys.stdout)
    writer.writerow(["url", "difficulty"])

    for url in urls:
        parsed = parse_url(url)
        if parsed is None:
            print(f"# could not parse URL: {url}", file=sys.stderr)
            writer.writerow([url, ""])
            continue

        difficulty = ratings.get(parsed)
        writer.writerow([url, difficulty if difficulty is not None else ""])


if __name__ == "__main__":
    main()
