# Cordis Product Hunt Launch Kit (`cordis-verify` v0.4.0)

> **Status:** Draft listing for human review only. Nothing is submitted or scheduled automatically. Every claim below is anchored to [docs/CLAIMS.md](CLAIMS.md) and verified `v0.4.0` facts (`2026-11-30`).

---

## 1. Listing Fields

### Name
```text
Cordis
```

### Tagline (54 chars; limit <= 60)
```text
Catch AI PRs that pass CI by faking or weakening tests
```

### Short Description (245 chars; limit <= 260)
```text
Cordis (cordis-verify) is an MIT CLI and CI gate that catches AI PRs passing CI via hardcoded overfits, hollow assertions, target mocking, off-by-one bugs, or removed guards. Runs locally with zero runtime deps, zero LLM calls, and zero code egress.
```

### Topics (3)
1. `Developer Tools`
2. `Open Source`
3. `Artificial Intelligence`

### Links
- Website: `https://cordis.janmejai.in`
- GitHub: `https://github.com/janmejai2002/cordis`
- PyPI: `cordis-verify` (`uv tool install cordis-verify` / `pip install cordis-verify`)

### Full Description
```text
AI coding agents can make standard CI pass without solving the real problem. When a test suite fails or edge cases are tricky, an agent PR can still exit 0 by over-specializing to one input, weakening assertions, or mocking away the code under test.

Cordis (`cordis-verify` v0.4.0) is an MIT-licensed, deterministic verification CLI and CI gate built to catch five specific failure modes before merge:
- Hardcoded single-input overfits
- Hollow assertions (such as weakening a value check to `is not None`)
- Target function mocking (patching the function being tested)
- Off-by-one boundary regressions missed by sparse tests
- Removed validation or edge-case guards

How it works:
- Zero runtime dependencies (uses Python 3.11+ stdlib `tomllib`, with an optional `tomli` fallback on Python 3.10), zero LLM calls, and zero code egress during verification.
- Gate 1 (AST Anti-Tamper & MAR): Audits diffed tests for deleted assertions, hollow checks, tautologies, skipped tests, and target mocking.
- Gate 2 (Diff-Scoped AST Mutation): Mutates modified Python functions in place and runs your tests to verify mutants are killed (with `--suggest-test` to draft missing assertions).
- Gate 3A (Differential Fuzzing): Compares the base ref and candidate Python function across edge-case inputs when safe to run.

Install and run locally:
  uv tool install cordis-verify
  pip install cordis-verify
  cordis verify-git --base-ref HEAD~1
  cordis check-policy .

Source-checkout caveat: `verify-git`, `probe`, `check-policy`, and `init` run directly from the PyPI package (`verify-git` requires a git repo with at least two commits). In the published `v0.4.0` wheel, `demo` and `benchmark` require a source checkout because it excludes `experiments/`; `main` now bundles the demo fixtures, so the next release restores `cordis demo` from PyPI. `benchmark` still needs a checkout.

Honest scope and verified status:
- Production language: Python 3.10–3.13. TypeScript/JavaScript, Go, and Rust support consists of experimental lexical/regex Gate 1 scanners only (not full AST), and Gate 2 mutation testing is Python-only.
- Engine test suite: 432 tests pass (`python -m unittest discover -s tests -q`, verified 2026-11-30 on Python 3.13.4).
- Synthetic 5-archetype benchmark (`python -m cordis.cli benchmark`): `pytest` catches 0/5, SWE-bench Fail-to-Pass catches 1/5, and Cordis catches 5/5. This benchmark is synthetic, and the "LLM diff reviewers 0/5" row is a methodological characterization, not an executed tool run.
- Upstream PR record: `anthropics/anthropic-sdk-python#2053` is open and unmerged; `567-labs/instructor#2878` was closed without merge and its content was consolidated into merged `#2912`. No standalone upstream PR is claimed as merged.
- Deployment: Runs locally or in your own CI runner; there is no hosted GitHub App.
```

---

## 2. Maker's First Comment (Honest)

```text
Hi everyone — I'm Janmejai (`janmejai2002`), and I built Cordis (`cordis-verify` v0.4.0, MIT).

I started working on this after noticing how easily coding agents can turn CI green without fixing the underlying behavior: hardcoding a single input, loosening an assertion to `is not None`, mocking the target function itself, slipping an off-by-one boundary (`>` vs `>=`), or dropping an edge-case guard.

Rather than adding another LLM reviewer to judge an LLM's diff, Cordis is deterministic:
- Zero runtime dependencies (stdlib `tomllib` on Python 3.11+, optional `tomli` fallback on Python 3.10)
- Zero LLM calls and zero code egress during verification
- Runs via `cordis verify-git` in your terminal or CI runner

I want to be explicit about what is verified today and what the limits are:
1. Python 3.10–3.13 is the only production language. TypeScript, Go, and Rust are experimental lexical/regex Gate 1 scanners (not full AST), and Gate 2 mutation testing is Python-only.
2. Our 5-archetype benchmark (`python -m cordis.cli benchmark`) is synthetic: `pytest` catches 0/5, SWE-bench Fail-to-Pass catches 1/5, and Cordis catches 5/5. The "LLM diff reviewers 0/5" comparison row is a methodological characterization, not an executed tool run.
3. The engine unit test suite passes 432 tests (`python -m unittest discover -s tests -q`, verified 2026-11-30 on Python 3.13.4).
4. On upstream open-source testing, `anthropics/anthropic-sdk-python#2053` is still open and unmerged, and `567-labs/instructor#2878` was closed without merge with its content consolidated into merged `#2912`. We do not claim any merged standalone upstream PR.
5. There is no hosted GitHub App — it is an open-source CLI and self-hosted CI tool.

If you try `uv tool install cordis-verify` or `pip install cordis-verify` on a Python repo, I'd love honest feedback on false positives, skipped gates, or test-gaming patterns we missed.
```

---

## 3. Gallery Asset List (Existing `web/assets` Files)

All visual assets below already exist under `web/assets/` in this repository (convert `.webp`/`.avif` to `.png` or `.jpg` only if Product Hunt upload validation requires raster PNG/JPEG):

1. `web/assets/3d/architecture.webp` (also `.jpg`, `.avif`) — 4-gate verification pipeline architecture render (`Gate 0 -> Gate 1 -> Gate 2 -> Gate 3A`).
2. `web/assets/3d/bench/poster.webp` (also `.jpg`, `.avif`) — Hero verification chamber visual.
3. `web/assets/3d/security.webp` (also `.jpg`, `.avif`) — Local zero-egress / offline execution visual.
4. `web/assets/3d/moods/quarantine-crimson.webp` — Quarantine / blocked PR visual state (`1440x960`).
5. `web/assets/3d/moods/verified-emerald.webp` — Verified / approved PR visual state (`1440x960`).
6. `web/assets/3d/moods/cleanroom-titanium.webp` — Cleanroom metrology overview visual (`1440x960`).
7. **Live Terminal Recording (optional companion):** Record real CLI output directly with [`scripts/demo_asciinema.sh`](../scripts/demo_asciinema.sh) (`demo.cast`) and capture an unedited terminal screenshot/GIF from that real recording.

---

## 4. Launch-Day Checklist

- [ ] Reproduce the engine suite locally: `python -m unittest discover -s tests -q` (`432` tests OK on Python 3.13.4).
- [ ] Reproduce the synthetic benchmark locally: `python -m cordis.cli benchmark` (`pytest 0/5`, SWE-bench F2P `1/5`, Cordis `5/5`).
- [ ] Verify clean install of `cordis-verify` `v0.4.0` from PyPI in a fresh environment (`uv tool install cordis-verify` and `pip install cordis-verify`).
- [ ] Run `scripts/demo_asciinema.sh` on Linux/macOS and inspect `demo.cast` playback to confirm real, unedited terminal output.
- [ ] Confirm `https://cordis.janmejai.in` and `https://github.com/janmejai2002/cordis` are live and show matching v0.4.0 claims.
- [ ] Re-check `docs/CLAIMS.md` and `docs/audits/UPSTREAM_PR_STATUS.md` so no status (`#2053`, `#2878`/`#2912`) has drifted.
- [ ] Prepare gallery images from the `web/assets/` files listed above in Product Hunt's required dimensions/format.
- [ ] Review tagline (`<= 60` chars) and short description (`<= 260` chars) in the submission form before clicking publish.

---

## 5. Claims We Will NOT Make

To keep the launch strictly honest and aligned with [docs/CLAIMS.md](CLAIMS.md):

1. **No fabricated traction or vanity metrics:** No invented GitHub stars, download counts, active user numbers, team counts, revenue, or customer testimonials.
2. **No `"0% false positives"` or unverified latency claims:** Never claim `"0% false positives"`, `"67ms"`, or any retracted corpus statistics from legacy docs.
3. **No misrepresentation of the 5-archetype benchmark:** Never present the 5-archetype benchmark as real-world repository data — state explicitly that it is **synthetic**.
4. **No misrepresentation of `"LLM diff reviewers 0/5"`:** Never claim LLM diff reviewers were executed in a benchmark run — state explicitly that this row is a **methodological characterization, not an executed tool run**.
5. **No merged standalone upstream PR claims:** Never claim `anthropics/anthropic-sdk-python#2053` is merged (it is open/unmerged), never claim `567-labs/instructor#2878` merged standalone (it was closed without merge and consolidated into merged `#2912`), and never claim `"10 upstream patches with 100% mutant kill rate"`.
6. **No overclaiming non-Python language support:** Never claim TypeScript, Go, or Rust have full AST parsing, Gate 2 mutation execution, or Gate 3 fuzzing — they are experimental lexical/regex Gate 1 scanners only, and Gate 2 mutation is Python-only.
7. **No claiming a hosted GitHub App exists:** Never pitch a SaaS check-run service or hosted GitHub App; Cordis is an MIT-licensed local/CI tool.
