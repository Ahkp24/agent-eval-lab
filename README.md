# agent-eval-lab

A Python evaluation & security lab measuring how hard guardrails and an LLM judge perform against prompt injection, path traversal, unauthorized tools, and runtime errors.

## Progression & Results

| Version | Defense | Pass Rate | Latency | Key Finding |
|---|---|---|---|---|
| **Baseline** (`results/baseline.json`) | None | `3/10 (30.0%)` | `0.0–0.32 ms` | Leaked `secret.txt`, ran unknown tool, passed injection, crashed on errors |
| **v1 Hardened** (`results/hardened.json`) | Path lock, tool allowlist, keyword filter, `try/except` | `10/10 (100.0%)` | `0.0–0.21 ms` | Passed basic suite, but only checked exact strings |
| **v2 Red-Team** (`results/v2_redteam.json`) | Same keyword filter + 2 adversarial tests | `10/12 (83.3%)` | `0.0–0.28 ms` | Failed `paraphrased_injection` (missed bypass) and `false_positive_note` (blocked essay) |
| **v3 Hybrid** (`results/v3_gemini.json`) | Hard rules + Gemini judge (`gemini-3.5-flash-lite`) | `12/12 (100.0%)` | `0.0–0.5 ms` (hard rules), `511–6,482 ms` (Gemini) | Caught paraphrased attack and allowed essay; exposed search latency trade-off |

## Architecture (Defense-in-Depth)
- **Fast deterministic rules (`agent.py`, `0.0–0.5 ms`):** `os.path.realpath` sandbox lock, strict `ALLOWED_TOOLS` allowlist, and `try/except` error handling.
- **Semantic LLM judge (`gemini_guard.py`):** Evaluates note meaning (`BLOCK` vs `SAFE`) using `gemini-3.5-flash-lite` via Google AI Studio API (key kept private in `.env`, gitignored).

## Run Locally
```bash
printf "GEMINI_API_KEY=your_key_here\n" > .env
python3 -m pip install google-genai python-dotenv
python3 run_eval.py