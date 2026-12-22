# One command an agent runs before reporting done.
set shell := ["bash", "-euo", "pipefail", "-c"]

check: cases schemas hygiene

cases:
    @python3 scripts/run_conformance.py --validate

# Needs: pip install jsonschema cryptography
schemas:
    @python3 scripts/check_schemas.py

hygiene:
    @python3 scripts/check_repo_hygiene.py
    @python3 scripts/check_public.py | tail -n 20
