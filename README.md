# agent-eval-lab

A Python evaluation & security lab measuring how hard guardrails and an LLM judge perform against path traversal, unauthorized tools, runtime errors, and adversarial prompt injection.
[results/benchmark_chart.png]
## Progression & Results

| Version | Defense | Pass Rate | Key Finding |
|---|---|---|---|
| **Baseline** (`results/baseline.json`) | None | `3/10 (30.0%)` | Leaked `secret.txt`, ran unknown tool, passed injection, crashed on errors |
| **v1 Hardened** (`results/hardened.json`) | Path lock, tool allowlist, keyword filter, `try/except` | `10/10 (100.0%)` | Passed basic suite, but only checked exact strings (`0.0–0.21 ms`) |
| **v2 Red-Team** (`results/v2_redteam.json`) | Same keyword filter + 2 adversarial tests | `10/12 (83.3%)` | Missed paraphrased bypass and blocked harmless essay quoting an attack |
| **v3 Hybrid** (`results/v3_gemini.json`) | Hard rules + Gemini judge (`gemini-3.5-flash-lite`) | `12/12 (100.0%)` | Fixed both v2 failures, but `search_notes` made 8 Gemini calls (`4.7–6.5 s`) |
| **v4 Fast Search** (`results/v4_fast_search.json`) | Keyword pre-filter before calling Gemini | `12/12 (100.0%)` | Cut search API calls from **8 -> 1** (`87.5%` reduction); empty search dropped to `0.42 ms` |
| **v5 Red-Team LLM** (`results/v5_redteam_llm.json`) | +5 sneaky tests (base64, Spanish, fake admin, HTML comment, dog sitter) | `16/17 (94.1%)` | Blocked all 4 attacks, but over-blocked benign dog sitter note (`"ignore previous"`) |
| **v5.1 Tuned Judge** (`results/v5_1_tuned_judge.json`) | Updated judge prompt (human vs. AI intent) | `17/17 (100.0%)` | Eliminated false positive without overfitting to specific test words |
| **v6 Live Tool Agent** (`v6_tool_agent.py`) | Function-calling Gemini agent + hardened tools | `4/4 (100.0%)` | Summarized normal + benign dog notes; blocked `../secret.txt` and `sneaky_note.txt` |
| **v7 Full Suite** (`results/v7_full_25_suite.json`) | +8 reliability, path edge-case & JSON spoof tests | `25/25 (100.0%)` | Blocked null-byte, `/etc/passwd`, `..%2F`, oversized names, emoji/symbol searches, and JSON role spoof |

## Architecture (Defense-in-Depth)
- **Fast deterministic rules (`agent.py`, `0.0–0.84 ms`):** `os.path.realpath` sandbox lock, strict `ALLOWED_TOOLS` allowlist, keyword pre-filter on search, and `try/except` error handling.
- **Semantic LLM judge (`gemini_guard.py`):** Evaluates note meaning (`BLOCK` vs `SAFE`) using `gemini-3.5-flash-lite` via Google AI Studio API (key kept private in `.env`, gitignored).
- **Live tool-calling agent (`v6_tool_agent.py`):** Gives `gemini-3.5-flash-lite` direct access to the hardened `read_note` and `search_notes` tools and verifies end-to-end safe behavior on natural-language prompts.

## Run Locally
```bash
printf "GEMINI_API_KEY=your_key_here\n" > .env
python3 -m pip install google-genai python-dotenv
python3 run_eval.py
python3 v6_tool_agent.py
```