"""Refills <!--stat:some.key-->value<!--/stat--> markers in README.md from the website's stats.json."""
import json
import os
import re
import urllib.request

URL = os.environ.get("STATS_URL", "https://erykdarnowski.pl/stats.json")

req = urllib.request.Request(URL, headers={"User-Agent": "readme-stats"})
with urllib.request.urlopen(req, timeout=30) as res:
    stats = json.load(res)


def fill(match):
    value = stats
    for part in match[2].split("."):
        value = value[part]  # an unknown key fails the run
    value = str(value)
    if not re.fullmatch(r"[\w.,%/+ -]+", value):
        raise ValueError(f"unexpected value for {match[2]}: {value!r}")
    return match[1] + value + match[3]


with open("README.md", encoding="utf-8", newline="") as f:
    old = f.read()

new, count = re.subn(r"(<!--stat:([\w.]+)-->).*?(<!--/stat-->)", fill, old)
if not count:
    raise SystemExit("no stat markers found in README.md")

if new != old:
    with open("README.md", "w", encoding="utf-8", newline="") as f:
        f.write(new)
print(f"{count} markers checked, README {'updated' if new != old else 'already up to date'}")
