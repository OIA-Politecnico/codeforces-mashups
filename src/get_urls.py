import re
import sys

if len(sys.argv) != 2:
    print("Usage: python extract_urls.py <file>")
    sys.exit(1)

filename = sys.argv[1]

with open(filename, "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

# Simple URL regex
url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'

urls = re.findall(url_pattern, text)

for url in urls:
    print(url)
