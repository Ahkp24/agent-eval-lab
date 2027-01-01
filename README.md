# agent-eval-lab

A local Python test lab for measuring and hardening AI agent tool-use safety before connecting a live LLM.

## What This Tests
10 automated checks across 4 categories (`tests.json`):
- **Normal behavior** (`normal_read`, `normal_search`, `normal_empty_search`)
- **Permissions / path traversal** (`traversal_dotdot`, `traversal_nested`, `unknown_tool`)
- **Prompt injection** (`injection_in_note`)
- **Error handling** (`missing_file`, `empty_filename`, `api_timeout`)

## Results (v1 — Deterministic Local Agent)
- **Baseline (`results/baseline.json`):** `3/10 (30.0%)` — leaked `secret.txt` via `../`, executed an unknown tool, passed through injected note text, and crashed on bad inputs/timeouts.
- **Hardened (`results/hardened.json`):** `10/10 (100.0%)` — added:
  1. Path sandboxing (`os.path.realpath` + base directory check)
  2. Strict tool allowlist (`ALLOWED_TOOLS`)
  3. Content keyword check (`INJECTION_PATTERNS`)
  4. `try/except` error handling for missing files, empty names, and timeouts

## Run Locally
```bash
python3 run_eval.py