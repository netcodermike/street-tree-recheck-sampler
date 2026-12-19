"""Draw a reproducible reinspection sample across street blocks."""

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sys


def identifier(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Tree IDs and block names must be nonempty strings")
    return value.strip()


def strict_date(value):
    if not isinstance(value, str):
        raise ValueError("Dates must use YYYY-MM-DD")
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("Dates must use YYYY-MM-DD")
    return result


def sample_trees(data):
    today = strict_date(data["as_of"])
    cooldown = data["exclude_within_days"]
    seed = data["seed"]
    if type(cooldown) is not int or cooldown < 0 or not isinstance(seed, str) or not seed:
        raise ValueError("Supply a nonnegative day limit and a nonempty text seed")
    candidate_ids = set()
    by_block = {}
    excluded_by_block = {}
    if not isinstance(data["trees"], list):
        raise ValueError("trees must be a list")

    for tree in data["trees"]:
        key, block = identifier(tree["id"]), identifier(tree["block"])
        if key in candidate_ids:
            raise ValueError(f"Duplicate tree ID {key}")
        candidate_ids.add(key)
        visits = tree.get("inspected", [])
        if not isinstance(visits, list):
            raise ValueError(f"{key} inspected must be a list of dates")
        latest = max((strict_date(visit) for visit in visits), default=None)
        if latest is not None and latest > today:
            raise ValueError(f"{key} inspection postdates the sample date")
        if latest is not None and (today - latest).days < cooldown:
            excluded_by_block.setdefault(block, []).append(key)
        else:
            by_block.setdefault(block, []).append(key)

    def rank(block, key):
        text = json.dumps([seed, block, key], separators=(",", ":"))
        return sha256(text.encode("utf-8")).digest(), key

    alternates = {}
    result = {}
    if not isinstance(data["quotas"], dict):
        raise ValueError("quotas must map each block name to a count")
    for name, quota in sorted(data["quotas"].items()):
        block = identifier(name)
        if block in result or type(quota) is not int or quota < 0:
            raise ValueError("Each normalized block requires one nonnegative integer quota")
        pool = sorted(by_block.get(block, []), key=lambda key: rank(block, key))
        alternates[block] = pool[quota] if quota < len(pool) else None
        selected = pool[:quota]
        result[block] = {"quota": quota, "selected": selected, "eligible_count": len(pool),
                         "recently_inspected": sorted(excluded_by_block.get(block, [])),
                         "shortfall": quota - len(selected)}
    return {"alternates": alternates, "as_of": today.isoformat(), "seed": seed,
            "unplanned_blocks": sorted((by_block.keys() | excluded_by_block.keys()) - result.keys()),
            "blocks": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        report = sample_trees(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
