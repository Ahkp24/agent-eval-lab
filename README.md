# agent-eval-lab

A Python evaluation & security lab measuring how deterministic guardrails and a fail-closed LLM judge perform against path traversal, unauthorized tools, runtime errors, reliability edge cases, and adversarial prompt injection.

![Benchmark Chart](results/benchmark_chart.png)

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
| **v7 Full Suite** (`results/v7_full_25_suite.json`) | +8 reliability, path edge-case & JSON spoof tests | `25/25 (100.0%)` | Expanded coverage across all 4 categories |
| **v8 Audit Hardened** (`results/v8_hardened_audit.json`) | Fail-closed judge, `system_instruction` + `<untrusted_note>` delimiters, `temperature=0`, explicit null-byte/URL-decode/length guards, exit code 1 on failure | `25/25 (100.0%)` | Removed fail-open risk and rejected unexpected crashes in `run_eval.py` |

## Architecture (Defense-in-Depth)
- **Fast deterministic rules (`agent.py`):** Explicit null-byte, length, and URL-decoded path sandbox checks (`os.path.realpath`), strict `ALLOWED_TOOLS` allowlist, keyword pre-filter on search, and structured error handling.
- **Fail-closed semantic LLM judge (`gemini_guard.py`):** Separates system rules from `<untrusted_note>` input with `temperature=0.0` using `gemini-3.5-flash-lite` (defaults to `BLOCK` on any malformed output or API error).
- **Live tool-calling agent (`v6_tool_agent.py`):** Routes Gemini function calls through `run_agent()` with `temperature=0.0` and lazy client initialization.

## Run Locally
```bash
cp .env.example .env   # add your free Google AI Studio GEMINI_API_KEY
python3 -m pip install -r requirements.txt
python3 run_eval.py
python3 v6_tool_agent.py
```

## Limitations
- Benchmark scores reflect single-run evaluations on a 25-case synthetic test suite; LLM behavior can still vary across repeated trials and unseen attack phrasing.
- Next steps for production scale: add multi-trial consistency runs (`k=3`), expand to 100+ automated attacks (e.g., Garak), and wire `run_eval.py` into GitHub Actions CI.
