#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate every example-*.json in standards/ against the schema in the same folder,
and check that the schemas refuse a few bodies the standards forbid.

Usage: python3 scripts/check_schemas.py   (needs: pip install jsonschema)
"""
import copy
import json
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent

# (folder, mutation, why) cases that must NOT validate.
MUST_FAIL = [
    ("tgs-03-package", lambda m: m.update(encryption="buyer-bound"), "v1 readers reject encryption"),
    ("tgs-03-package", lambda m: m["cost"].update(min_level=4), "resource levels are 1 to 3"),
    ("tgs-13-signals", lambda m: m.pop("stop_loss"), "an open signal needs a stop"),
    ("tgs-13-signals", lambda m: m["size"].update(mode="lots"), "lots are never sent"),
    ("tgs-13-signals", lambda m: m["size"].update(mode="fraction"), "fraction only for close"),
    ("tgs-06-api", lambda m: m["methods"][0]["can"].append("withdraw"), "no connection can withdraw"),
    ("tgs-06-api", lambda m: m["safety"].update(no_withdrawal=False), "every entry states no withdrawal"),
    ("tgs-06-api", lambda m: m["safety"].pop("no_withdrawal"), "the withdrawal rule is required"),
    ("tgs-06-api", lambda m: m.update(type="funds.withdrawn"), "unknown event types are refused"),
]


def main() -> int:
    problems = []
    checked = 0
    for schema_path in sorted((ROOT / "standards").glob("*/*.schema.json")):
        siblings = list(schema_path.parent.glob("*.schema.json"))
        # One schema in a folder: every example belongs to it. Several: example-<stem>*.json.
        pattern = "example-*.json" if len(siblings) == 1 else f"example-{schema_path.name[:-len('.schema.json')]}*.json"
        schema = json.loads(schema_path.read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)
        for ex in sorted(schema_path.parent.glob(pattern)):
            checked += 1
            body = json.loads(ex.read_text())
            for e in validator.iter_errors(body):
                problems.append(f"{ex.relative_to(ROOT)}: /{'/'.join(map(str, e.path))}: {e.message}")
            for folder, mutate, why in MUST_FAIL:
                if folder != schema_path.parent.name:
                    continue
                bad = copy.deepcopy(body)
                try:
                    mutate(bad)
                except (KeyError, IndexError, TypeError):
                    continue  # mutation is for the other schema in this folder
                if validator.is_valid(bad):
                    problems.append(f"{ex.relative_to(ROOT)}: schema accepts a body it must refuse ({why})")
    for p in problems:
        print(p)
    print(f"check_schemas: {checked} examples, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
