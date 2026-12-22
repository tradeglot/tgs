#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate every example-*.json in standards/ against the schema in the same folder,
check that the schemas refuse a few bodies the standards forbid, and verify the signed test
vectors (canonical JSON, hashes, Ed25519 signatures).

Usage: python3 scripts/check_schemas.py   (needs: pip install jsonschema cryptography)
"""
import base64
import copy
import hashlib
import json
import sys
from pathlib import Path

import jsonschema
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROOT = Path(__file__).resolve().parent.parent

# (folder, mutation, why) cases that must NOT validate.
MUST_FAIL = [
    ("tgs-03-package", lambda m: m.update(encryption="buyer-bound"), "v1 readers reject encryption"),
    ("tgs-03-package", lambda m: m["cost"].update(min_level=4), "resource levels are 1 to 3"),
    ("tgs-03-package", lambda m: m["compiler"].update(bytecodeVersion=1 - m["compiler"]["bytecodeVersion"]),
     "cost and portability belong to compiled packages, and only to them"),
    ("tgs-13-signals", lambda m: m.pop("stop_loss" if m["action"] == "open" else "position_key"),
     "an open signal needs a stop; every signal names its position"),
    ("tgs-13-signals", lambda m: m["size"].update(mode="lots"), "lots are never sent"),
    ("tgs-13-signals", lambda m: m["size"].update(mode="equity_pct" if m["action"] == "close" else "fraction"),
     "fraction for close, and only for close"),
    ("tgs-13-signals", lambda m: m["order"].update(type="stop"), "1.0 has market and limit orders"),
    ("tgs-13-signals", lambda m: m["order"].update(type="limit"), "a limit order needs its price"),
    ("tgs-13-signals", lambda m: m.update(stop_loss={"unit": "price", "distance": "-1.00"}) if m["action"] != "modify"
     else m.update(size={"mode": "risk_pct", "value": "1.0"}), "only modify moves a stop; modify never changes size"),
    ("tgs-06-api", lambda m: m["methods"][0]["can"].append("withdraw"), "no connection can withdraw"),
    ("tgs-06-api", lambda m: m["safety"].update(no_withdrawal=False), "every entry states no withdrawal"),
    ("tgs-06-api", lambda m: m["safety"].pop("no_withdrawal"), "the withdrawal rule is required"),
    ("tgs-06-api", lambda m: m.update(type="funds.withdrawn"), "unknown event types are refused"),
]


def canonical(value) -> bytes:
    """RFC 8785 for these files: ASCII keys, and no numbers that are not integers."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def verifies(public_key: str, signature: str, data: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(unb64(public_key)).verify(unb64(signature), data)
        return True
    except InvalidSignature:
        return False


def check_vectors() -> list[str]:
    """Problems of the published test vectors of TGS-3 (§4, §5) and TGS-13 (§2)."""
    problems = []

    def expect(ok: bool, what: str) -> None:
        if not ok:
            problems.append(f"test vector: {what}")

    folder = ROOT / "standards" / "tgs-03-package"
    vector = json.loads((folder / "test-vector.json").read_text())
    body = canonical(json.loads((folder / vector["manifest"]).read_text()))
    digest, sig = hashlib.sha256(body).digest(), vector["signature"]
    expect(body.decode() == vector["canonical"], "TGS-3 canonical manifest")
    expect("sha256:" + digest.hex() == vector["packageHash"], "TGS-3 package hash")
    key_id = hashlib.sha256(unb64(sig["publicKey"])).digest()
    expect(unb64(sig["keyId"]) == key_id, "TGS-3 key id")
    expect(verifies(sig["publicKey"], sig["signature"], digest), "TGS-3 signature")

    folder = ROOT / "standards" / "tgs-13-signals"
    vector = json.loads((folder / "test-vector.json").read_text())
    for path in sorted(folder.glob("example-*.json")):
        message = json.loads(path.read_text())
        sig = message.pop("signature")
        body = canonical(message)
        if path.name == vector["message"]:
            expect(body.decode() == vector["canonical"], "TGS-13 canonical message")
        expect(sig["key_id"] == vector["publicKey"]["kid"], f"TGS-13 key id of {path.name}")
        expect(verifies(vector["publicKey"]["x"], sig["value"], body), f"TGS-13 signature of {path.name}")
    return problems


def main() -> int:
    problems = check_vectors()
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
